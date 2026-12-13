# MarketSentinel 1.2 — final laboratory specification

**Purpose:** reproducible synthetic electronic-market surveillance, cybersecurity monitoring, explainable detection and evidence-based investigation.

| Subsystem | Delivered |
|---|---|
| Event processing | Seeded order lifecycle, signed ingestion, reconstructed book, replay and local inference |
| Detection | Isolation Forest, gradient boosting, deterministic rules, validation-selected blend |
| Explanation | Feature substitution on flagged events and exact single-reference Shapley on the first flagged scored event per detailed fixture |
| Visual intelligence | OHLC, volume, depth, spread, imbalance, liquidity heatmap, category donut, treemap, account graph, Sankey, score/PR curves, waterfall, evidence hierarchy and feature shift |
| Evidence | Hash chain, signed checkpoint, reconstructed incident verification, offline verifier, optional separate anchor export |
| Investigation | Browser-local notes and optional role-protected SQLite casebook |
| Governance | Held-out event/episode metrics, signed model snapshot and controlled tamper tests |
| Deployment | Public static replay, loopback Python server, Docker static replay, CI and commit-verified Pages |

Intentionally excluded: real trading connectivity, complete exchange matching, actual intent attribution, enterprise IAM and independently operated immutable storage. Local roles protect the optional casebook API only, not public synthetic replay. Unusual activity and concentration labels do not establish spoofing, layering or wash trading. No real-market compliance claim. Performance targets remain measured rather than guaranteed.

[Model card](model-card.md) · [Benchmark](benchmark.md) · [Local casebook](local-casebook.md) · [CI](https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance/actions/workflows/ci.yml)

Regression verification includes real loopback HTTP requests: unauthorized evidence denial, viewer write denial, analyst write, persistent case listing and review read, evidence retrieval, audit retrieval and separate anchor export. Pages checks the public release identity against the deployed commit.

## Security maintenance

The offline verifier distinguishes JSON booleans from numbers while accepting equivalent integer/float representations from browser exports; malformed rows and invalid pinned keys fail verification. Ledger indices and checkpoint counts require integer types. Local HEAD requests enforce the loopback Host policy and do not access API routes. Regression tests are included in CI, which also runs weekly on the default branch when GitHub Actions scheduling is enabled. The signature does not cover arbitrary outer fixture metadata or analyst notes, and an embedded key is not independent proof of authenticity. Production limitations above remain unchanged.
