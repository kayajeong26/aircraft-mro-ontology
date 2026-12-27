import json
import pickle
import sys
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset

ROOT_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_DIR / "src" / "telemetry"))

from sql_feature_store import prepare_fd001_datasets  # noqa: E402

MODEL_DIR = ROOT_DIR / "models"
METRICS_OUT = ROOT_DIR / "data" / "extracted" / "layer0_training_metrics.json"


class TurbofanRULCNN(nn.Module):
    """1D-CNN + MLP head for Turbofan Remaining Useful Life (RUL) prediction."""

    def __init__(self, in_features: int):
        super().__init__()
        self.conv = nn.Sequential(
            nn.Conv1d(in_features, 64, kernel_size=3, padding=1),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Conv1d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.AvgPool1d(kernel_size=6, stride=6),
        )
        self.head = nn.Sequential(
            nn.Flatten(),
            nn.Linear(128 * 5, 256),
            nn.ReLU(),
            nn.Dropout(0.15),
            nn.Linear(256, 64),
            nn.ReLU(),
            nn.Linear(64, 1),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: (batch, seq_len, in_features) -> (batch, in_features, seq_len)
        x = x.transpose(1, 2)
        feat = self.conv(x)
        return self.head(feat).squeeze(-1)


def compute_rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y_pred - y_true) ** 2)))


def compute_nasa_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """NASA Asymmetric Scoring Function (penalizes late/over-predicted RUL more heavily)."""
    d = y_pred - y_true
    scores = np.where(d < 0, np.exp(-d / 13.0) - 1.0, np.exp(d / 10.0) - 1.0)
    return float(np.sum(scores))


def train_model(epochs: int = 25, batch_size: int = 256, lr: float = 1e-3, seed: int = 42):
    torch.manual_seed(seed)
    np.random.seed(seed)

    ds = prepare_fd001_datasets(window_size=30, rul_cap=125, random_state=seed)
    X_train, y_train = ds["X_train"], ds["y_train"]
    X_val, y_val = ds["X_val"], ds["y_val"]
    X_test, y_test = ds["X_test"], ds["y_test"]

    train_loader = DataLoader(
        TensorDataset(torch.from_numpy(X_train), torch.from_numpy(y_train)),
        batch_size=batch_size,
        shuffle=True,
    )

    in_features = X_train.shape[2]
    model = TurbofanRULCNN(in_features=in_features)
    optimizer = torch.optim.Adam(model.parameters(), lr=lr, weight_decay=1e-4)
    criterion = nn.MSELoss()

    best_val_rmse = float("inf")
    best_state = None

    for epoch in range(1, epochs + 1):
        model.train()
        for bx, by in train_loader:
            optimizer.zero_grad()
            pred = model(bx)
            loss = criterion(pred, by)
            loss.backward()
            optimizer.step()

        model.eval()
        with torch.no_grad():
            val_pred = model(torch.from_numpy(X_val)).numpy()
        val_rmse = compute_rmse(y_val, val_pred)
        if val_rmse < best_val_rmse:
            best_val_rmse = val_rmse
            best_state = {k: v.cpu().clone() for k, v in model.state_dict().items()}

        if epoch % 5 == 0 or epoch == 1:
            print(f"Epoch {epoch:02d}/{epochs} | Val RMSE: {val_rmse:.2f} cycles")

    model.load_state_dict(best_state)
    model.eval()
    with torch.no_grad():
        val_pred = np.clip(model(torch.from_numpy(X_val)).numpy(), 0, 125)
        test_pred = np.clip(model(torch.from_numpy(X_test)).numpy(), 0, 125)

    val_rmse = compute_rmse(y_val, val_pred)
    test_rmse = compute_rmse(y_test, test_pred)
    test_nasa = compute_nasa_score(y_test, test_pred)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    pt_path = MODEL_DIR / "rul_cnn_fp32.pt"
    torch.save(
        {
            "state_dict": model.state_dict(),
            "in_features": in_features,
            "window_size": ds["window_size"],
        },
        pt_path,
    )

    scaler_path = MODEL_DIR / "feature_scaler.pkl"
    with open(scaler_path, "wb") as f:
        pickle.dump(
            {
                "scaler": ds["scaler"],
                "active_sensors": ds["active_sensors"],
                "feature_cols": ds["feature_cols"],
                "window_size": ds["window_size"],
            },
            f,
        )

    metrics = {
        "dataset": "NASA C-MAPSS FD001",
        "train_windows": int(len(X_train)),
        "val_windows": int(len(X_val)),
        "test_units": int(len(X_test)),
        "n_sql_features": int(in_features),
        "val_rmse": round(val_rmse, 3),
        "test_rmse_capped125": round(test_rmse, 3),
        "test_nasa_score": round(test_nasa, 2),
    }
    METRICS_OUT.parent.mkdir(parents=True, exist_ok=True)
    METRICS_OUT.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print("\n=== Training Complete ===")
    print(json.dumps(metrics, indent=2))
    print(f"Saved model -> {pt_path}")
    print(f"Saved scaler -> {scaler_path}")


if __name__ == "__main__":
    train_model()
