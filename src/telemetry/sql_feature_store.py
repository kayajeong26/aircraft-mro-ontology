from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from sklearn.feature_selection import VarianceThreshold
from sklearn.model_selection import GroupShuffleSplit
from sklearn.preprocessing import StandardScaler

ROOT_DIR = Path(__file__).resolve().parents[2]
CMAPSS_DIR = ROOT_DIR / "data" / "cmapss"

CMAPSS_COLS = (
    ["unit_id", "cycle", "setting_1", "setting_2", "setting_3"]
    + [f"s{i}" for i in range(1, 22)]
)
ALL_SENSORS = [f"s{i}" for i in range(1, 22)]
# Constant sensors in FD001 (verified by VarianceThreshold on Train)
DEFAULT_ACTIVE_SENSORS = [
    "s2", "s3", "s4", "s7", "s8", "s9", "s11",
    "s12", "s13", "s14", "s15", "s17", "s20", "s21",
]


def load_fd001_raw(cmapss_dir: Path = CMAPSS_DIR) -> tuple[pd.DataFrame, pd.DataFrame, np.ndarray]:
    """Load raw FD001 train, test, and ground-truth final RUL arrays."""
    train_df = pd.read_csv(
        cmapss_dir / "train_FD001.txt", sep=r"\s+", header=None, names=CMAPSS_COLS
    )
    test_df = pd.read_csv(
        cmapss_dir / "test_FD001.txt", sep=r"\s+", header=None, names=CMAPSS_COLS
    )
    rul_test = pd.read_csv(
        cmapss_dir / "RUL_FD001.txt", sep=r"\s+", header=None, names=["RUL"]
    )["RUL"].to_numpy(dtype=np.float32)
    return train_df, test_df, rul_test


def compute_sql_features(df: pd.DataFrame, active_sensors: list[str] = DEFAULT_ACTIVE_SENSORS) -> pd.DataFrame:
    """
    Use DuckDB CTEs + Window Functions to compute rolling mean (20 cycles),
    rolling stddev (20 cycles), and 5-cycle sensor drift (LAG) per unit_id.
    """
    window_exprs = []
    for s in active_sensors:
        window_exprs.append(s)
        window_exprs.append(
            f"AVG({s}) OVER (PARTITION BY unit_id ORDER BY cycle "
            f"ROWS BETWEEN 19 PRECEDING AND CURRENT ROW) AS {s}_roll20_mean"
        )
        window_exprs.append(
            f"COALESCE(STDDEV_SAMP({s}) OVER (PARTITION BY unit_id ORDER BY cycle "
            f"ROWS BETWEEN 19 PRECEDING AND CURRENT ROW), 0.0) AS {s}_roll20_std"
        )
        window_exprs.append(
            f"({s} - COALESCE(LAG({s}, 5) OVER (PARTITION BY unit_id ORDER BY cycle), {s})) "
            f"AS {s}_drift5"
        )

    select_clause = ",\n        ".join(window_exprs)
    query = f"""
    WITH ordered_telemetry AS (
        SELECT *
        FROM raw_telemetry
        ORDER BY unit_id, cycle
    )
    SELECT
        unit_id,
        cycle,
        {select_clause}
    FROM ordered_telemetry
    ORDER BY unit_id, cycle
    """
    con = duckdb.connect(database=":memory:")
    con.register("raw_telemetry", df)
    feat_df = con.execute(query).df()
    con.close()
    return feat_df


def add_capped_rul(df: pd.DataFrame, cap: int = 125) -> pd.DataFrame:
    """Compute piece-wise linear RUL = min(max_cycle - cycle, cap) for offline training/val."""
    max_cycles = df.groupby("unit_id")["cycle"].transform("max")
    out = df.copy()
    out["RUL"] = np.minimum(max_cycles - out["cycle"], cap).astype(np.float32)
    return out


def prepare_fd001_datasets(
    window_size: int = 30,
    rul_cap: int = 125,
    random_state: int = 42,
) -> dict:
    """
    Strict train/val/test preparation with zero data leakage:
      - GroupShuffleSplit on train_FD001 by unit_id (80 train / 20 val)
      - VarianceThreshold + StandardScaler fit ONLY on train split
      - Sliding windows [window_size x n_features]
    """
    train_raw, test_raw, rul_test_final = load_fd001_raw()

    # Verify active sensors via VarianceThreshold on train units only
    gss = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=random_state)
    train_idx, val_idx = next(gss.split(train_raw, groups=train_raw["unit_id"]))
    train_units = set(train_raw.iloc[train_idx]["unit_id"].unique())
    val_units = set(train_raw.iloc[val_idx]["unit_id"].unique())

    vt = VarianceThreshold(threshold=1e-6)
    vt.fit(train_raw[train_raw["unit_id"].isin(train_units)][ALL_SENSORS])
    active_sensors = [s for s, keep in zip(ALL_SENSORS, vt.get_support()) if keep]

    # Compute DuckDB SQL features independently per split/stream
    train_feat = compute_sql_features(
        train_raw[train_raw["unit_id"].isin(train_units)], active_sensors
    )
    val_feat = compute_sql_features(
        train_raw[train_raw["unit_id"].isin(val_units)], active_sensors
    )
    test_feat = compute_sql_features(test_raw, active_sensors)

    train_feat = add_capped_rul(train_feat, cap=rul_cap)
    val_feat = add_capped_rul(val_feat, cap=rul_cap)

    feature_cols = [c for c in train_feat.columns if c not in ("unit_id", "cycle", "RUL")]

    # Fit StandardScaler ONLY on train_feat
    scaler = StandardScaler()
    train_feat[feature_cols] = scaler.fit_transform(train_feat[feature_cols])
    val_feat[feature_cols] = scaler.transform(val_feat[feature_cols])
    test_feat[feature_cols] = scaler.transform(test_feat[feature_cols])

    X_train, y_train, _ = build_sliding_windows(train_feat, feature_cols, window_size, has_rul=True)
    X_val, y_val, _ = build_sliding_windows(val_feat, feature_cols, window_size, has_rul=True)
    X_test, test_unit_ids = build_last_windows_for_test(test_feat, feature_cols, window_size)
    y_test = np.minimum(rul_test_final, rul_cap).astype(np.float32)

    return {
        "active_sensors": active_sensors,
        "feature_cols": feature_cols,
        "scaler": scaler,
        "window_size": window_size,
        "X_train": X_train,
        "y_train": y_train,
        "X_val": X_val,
        "y_val": y_val,
        "X_test": X_test,
        "y_test": y_test,
        "y_test_uncapped": rul_test_final,
        "test_unit_ids": test_unit_ids,
    }


def build_sliding_windows(
    df: pd.DataFrame, feature_cols: list[str], window_size: int = 30, has_rul: bool = True
):
    xs, ys, uids = [], [], []
    for uid, grp in df.groupby("unit_id", sort=True):
        arr = grp[feature_cols].to_numpy(dtype=np.float32)
        if len(arr) < window_size:
            continue
        ruls = grp["RUL"].to_numpy(dtype=np.float32) if has_rul else None
        for end in range(window_size, len(arr) + 1):
            xs.append(arr[end - window_size : end])
            uids.append(uid)
            if has_rul:
                ys.append(ruls[end - 1])
    X = np.stack(xs, axis=0)
    if has_rul:
        return X, np.array(ys, dtype=np.float32), np.array(uids)
    return X, np.array(uids)


def build_last_windows_for_test(
    df: pd.DataFrame, feature_cols: list[str], window_size: int = 30
) -> tuple[np.ndarray, np.ndarray]:
    """Extract the final window (left-padded with earliest row if < window_size) per test unit."""
    xs, uids = [], []
    for uid, grp in df.groupby("unit_id", sort=True):
        arr = grp[feature_cols].to_numpy(dtype=np.float32)
        if len(arr) < window_size:
            pad = np.repeat(arr[:1], window_size - len(arr), axis=0)
            arr = np.vstack([pad, arr])
        xs.append(arr[-window_size:])
        uids.append(uid)
    return np.stack(xs, axis=0), np.array(uids)


if __name__ == "__main__":
    ds = prepare_fd001_datasets()
    print("Active sensors (14):", ds["active_sensors"])
    print("Total SQL features:", len(ds["feature_cols"]))
    print("X_train:", ds["X_train"].shape, "X_val:", ds["X_val"].shape, "X_test:", ds["X_test"].shape)
