# Aerospace MRO Ontology (Microsoft DTDL v3 Standard)

This directory structures the Aircraft MRO Ontology following the **Microsoft Azure Open Digital Twins (`opendigitaltwins-*`)** repository convention using **DTDL v3 (`dtmi:dtdl:context;3`)** JSON-LD interfaces.

## Directory Layout

```text
ontology/
├── model/          # Modular DTDL v3 Interface schemas (dtmi:aero:mro:*;1)
├── samples/        # Concrete Digital Twin instance graphs grounded in FD001 & SCM data
├── tools/          # Automated DTDL JSON-LD & reference integrity validator
└── README.md
```

## Interface Hierarchy

- `dtmi:aero:mro:Aircraft;1` — Fleet ownership, dual-release jurisdiction, lessor PMA/USM rules, AOG hourly cost
- `dtmi:aero:mro:TurbofanEngine;1` — Edge telemetry (`predictedRulCycles`, sensor streams, `anomalyTriggered`)
- `dtmi:aero:mro:EngineComponent;1` — FAA maintenance manual component node + companion/alternative part links
- `dtmi:aero:mro:RotableComponent;1` *(extends `EngineComponent`)* — LLP cycle limits & Commercial METRIC (`S*`) parameters
- `dtmi:aero:mro:SupplyPart;1` — Airworthiness release tags, lead time, cure time, reorder level
- `dtmi:aero:mro:MaintenanceBase;1` — Main Base vs. Remote Airport handling surcharge, customs delay, in-house shop flag

## Validation

```bash
python ontology/tools/validate_dtdl.py
```
