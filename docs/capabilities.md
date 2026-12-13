# Capability and validation matrix

[Home](../README.md) · [Architecture](architecture.md) · [Model card](model-card.md)

| Original scope | Implemented laboratory capability | Boundary |
|---|---|---|
| Exchange and stream | Seeded order lifecycle; step/play/seek/replay and local fresh run | Not a matching exchange or live stream |
| Integrity and cybersecurity | Ed25519, schema, sequence, duplicate, explicit simulated service failure | No production PKI, identity access control or SIEM |
| Microstructure | Book, midpoint, executed OHLC/volume, spread, signed imbalance and liquidity heatmap | No consolidated market feed |
| AI and rules | Isolation Forest, boosting, rules, validation blend, local feature effects | No SHAP or calibrated risk; event-level synthetic labels |
| Investigation | Correlation, category distribution, flagged-account treemap, observed account graph, local review and export | No multiuser case database or proof of intent |
| Evidence | Hash chain, signed checkpoint, browser and offline exported fixture checks | Trust key must be independently pinned; analyst notes unsigned |
| Evaluation | Disjoint seeded partitions, PR curves, threshold explorer, timing benchmark | Targets remain experimental, not asserted |
| Deployment | Static public site, local Python server, Docker static replay | No public live API or regulatory certification |

Original production-scale requirements such as authenticated RBAC, external immutable checkpoint storage, live feed connectivity, and validated real-market classification are outside this safe synthetic laboratory release. A Sankey view and SHAP explanations are not included. See the [model card](model-card.md) and [threat model](threat-model.md).
