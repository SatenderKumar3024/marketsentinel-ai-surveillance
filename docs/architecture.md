# System architecture

[Home](../README.md) · [Threat model](threat-model.md) · [Model card](model-card.md) · [Data](dataset.md)

![System architecture](assets/architecture.svg)

| Module | Input → output | Boundary |
|---|---|---|
| Exchange | seed, instrument, scenario → order lifecycle | synthetic only; non-crossing quotes and referenced executions, not a venue matching engine |
| Ingest | signed packet → accepted/rejected status | strict schema, source key, sequence; rejected records cannot mutate book |
| Book | accepted event → depth and rolling features | integer ticks, resting quantity conservation |
| Intelligence | ten observable features → three detectors and hybrid score | no fixture label in feature vector |
| Correlation | flagged event → account/category incident | five-record gap, simple deterministic grouping |
| Ledger | packets and decisions → SHA-256 chain, Ed25519 checkpoint | different signing key for producer and checkpoint |
| API | bounded seed/instrument/scenario → fresh run | loopback, GET, one process; no production user authentication |
| Browser | generated replay → charts, review and export | read-only fixture plus browser-local analyst actions |

Static Pages executes no Python: CI generates the fixture and runs model inference first. Local server mode provides a fresh-run endpoint. Replay controls advance actual recorded events; stage indicators describe the current event, not live service telemetry. The UI does not use external CDNs.

Latency measures validation, book update, feature extraction, inference and flagged explanation, excluding source signing, ledger append, network and browser rendering. Playback speed is not event-processing throughput.

## Model and investigation detail
![Model pipeline](assets/detection-flow.svg)
![Evidence flow](assets/evidence-chain.svg)
![Deployment modes](assets/deployment.svg)
Trade candles aggregate only accepted referenced executions into ten-sequence buckets; the volume is executed quantity. Spread is in ticks and signed imbalance is (bid depth − ask depth)/(bid depth + ask depth). Incident category counts are flagged events, not confirmed misconduct. Review history is keyed by signed fixture head and persists in browser storage, not an authenticated server audit log.
