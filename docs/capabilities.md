# Capability and validation matrix

[Home](../README.md) · [Architecture](architecture.md) · [Model card](model-card.md)

| Original scope | Implemented laboratory capability | Boundary |
|---|---|---|
| Exchange and stream | Seeded order lifecycle; step/play/seek/replay and local fresh run | Not a matching exchange or live stream |
| Integrity and cybersecurity | Ed25519, schema, sequence, duplicate, explicit simulated service failure | Local role-gated casebook; no production PKI or SIEM |
| Microstructure | Book, midpoint, executed OHLC/volume, spread, signed imbalance and liquidity heatmap | No consolidated market feed |
| AI and rules | Isolation Forest, boosting, rules, validation blend, local feature effects and exact single-reference Shapley | No calibrated risk; event-level synthetic labels |
| Investigation | Correlation, category distribution, flagged-account treemap, observed account graph, local review, export and optional SQLite casebook | No production IAM or proof of intent |
| Evidence | Hash chain, signed checkpoint, browser/offline checks, signed model snapshot and separate operator anchors | Trust key must be independently pinned; analyst notes unsigned |
| Evaluation | Disjoint seeded partitions, PR curves, PR-AUC, episode recall, feature shift, threshold explorer, timing benchmark | Targets remain experimental, not asserted |
| Deployment | Static public site, local Python server, Docker static replay | No public live API or regulatory certification |

The release includes a data-driven Sankey, evidence hierarchy and single-reference Shapley waterfall. Optional local viewer/analyst roles and separate operator trust anchors are implemented; production IAM, independently operated immutable storage, live feed connectivity and validated real-market classification are outside the laboratory. See [final specification](release-specification.md) and [local casebook](local-casebook.md). See the [model card](model-card.md) and [threat model](threat-model.md).
