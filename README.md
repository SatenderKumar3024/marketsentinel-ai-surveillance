<div align="center">

# MarketSentinel · v1.2

[![MarketSentinel — AI Market Surveillance and Financial Cybersecurity](docs/assets/hero.svg)](https://satenderkumar3024.github.io/marketsentinel-ai-surveillance/)

**An executable financial-security laboratory: from signed synthetic orders to machine-learning alerts, cryptographic evidence and human investigation.**

[![Launch interactive lab](https://img.shields.io/badge/Launch-Interactive%20Lab-0D9488?style=for-the-badge)](https://satenderkumar3024.github.io/marketsentinel-ai-surveillance/)
[![CI](https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance/actions/workflows/ci.yml/badge.svg)](https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance/actions/workflows/ci.yml)
[![Pages](https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance/actions/workflows/pages.yml/badge.svg)](https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance/actions/workflows/pages.yml)
![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB)
![Scope](https://img.shields.io/badge/Data-Synthetic-0D9488)

[Live application](https://satenderkumar3024.github.io/marketsentinel-ai-surveillance/) · [Architecture](docs/architecture.md) · [Model card](docs/model-card.md) · [Threat model](docs/threat-model.md) · [Coverage matrix](docs/capabilities.md) · [Benchmark](docs/benchmark.md)

</div>

> **Synthetic research portfolio.** No live trading, real client identities, market-feed connection or finding of misconduct. Model scores are not calibrated probabilities.

## 01 · Intelligence command centre

[![Intelligence capability map](docs/assets/intelligence-map.svg)](https://satenderkumar3024.github.io/marketsentinel-ai-surveillance/)

| Market intelligence | Detection intelligence | Evidence intelligence |
|---|---|---|
| Integer-tick order book | Isolation Forest + boosting | Ed25519 event signatures |
| Executed-trade candles and volume | Deterministic surveillance rules | SHA-256 hash-linked records |
| Spread and depth imbalance | Validation-selected blend | Signed evidence checkpoint |
| Replay and seek controls | Local feature effects + Shapley example | Incident review and export |

**Try it now:** Open the [public dashboard](https://satenderkumar3024.github.io/marketsentinel-ai-surveillance/), choose an integrity-failure scenario, finish replay, inspect incidents, then verify the fixture and test a modified copy. Select unusual activity to examine model flags and open the model laboratory to compare detection methods.

## 02 · End-to-end architecture

[![System architecture](docs/assets/architecture.svg)](docs/assets/architecture.svg)

[Detailed component responsibilities, interfaces and trust boundaries](docs/architecture.md).

## 03 · AI and quantitative detection

[![Hybrid model and validation flow](docs/assets/detection-flow.svg)](docs/assets/detection-flow.svg)

Actual training and model inference are executed in Python. The validation set selects blend weights and alert threshold from documented candidates. Each of the three partitions has 3,840 independently seeded synthetic event rows. Actual metrics and selected weights appear in the deployed application. No prewritten accuracy figures.

[Model card](docs/model-card.md) · [Dataset provenance](docs/dataset.md)

## 04 · Cybersecurity and evidence engineering

[![Evidence preservation and investigation](docs/assets/evidence-chain.svg)](docs/assets/evidence-chain.svg)

The controlled integrity scenario covers invalid signatures, unauthorized sources, sequence gaps and malformed payloads. Duplicates and simulated model service failures have separate scenarios. Browser verification checks the signed chain and displayed rows; the offline verifier can check exported fixtures with an independently pinned key. Public analyst review history is local to the browser; optional local viewer/analyst tokens enable persistent SQLite case records. Model snapshots have a signed integrity manifest.

[Threat model](docs/threat-model.md) · [Investigation walkthrough](docs/demo-storyboard.md)

## 05 · Simulation and analytics

| Scenario | Observable test |
|---|---|
| Normal market | Baseline event processing |
| Unusual activity | Model and rule indicators |
| Account concentration | Account activity features and linked incidents |
| Duplicate | Replayed sequence rejected |
| Integrity failures | Four controlled source/signature/sequence/schema cases |
| Model service failure | Explicit unavailable score |
| High event count | Larger replay fixture |
| Regime shift | Normal-labelled change in quantity distribution |

GC-SIM, EQ-SIM and FX-SIM are fictional instruments. The application includes replay controls, event-derived OHLC/volume, depth, spread, imbalance, liquidity heatmap, account concentration treemap, score history, category distribution, account–incident graph, Sankey, Shapley waterfall, evidence hierarchy, feature shift, model evaluation and expandable architecture.

## 06 · Run locally or open the public demo

[![Deployment and reproducibility](docs/assets/deployment.svg)](docs/assets/deployment.svg)

~~~bash
git clone https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance.git
cd marketsentinel-ai-surveillance
python -m venv .venv
# Activate the virtual environment for your shell.
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m marketsentinel serve
~~~

Open http://127.0.0.1:8000 for fresh local inference. For static replay run `python -m marketsentinel build`, then `python -m http.server 8000 --bind 127.0.0.1 --directory site`. Docker: `docker compose up --build` (static replay).

Verify exported fixture: `python -m marketsentinel.verify_export investigation.json`. Pin the independently obtained public key with `--trusted-key HEX` for stronger verification.

## 07 · Local investigation and model governance

[![Governance architecture](docs/assets/governance.svg)](docs/assets/governance.svg)

[Authenticated local casebook](docs/local-casebook.md) · [Final release specification](docs/release-specification.md). The public site requires no credentials. The optional local server uses separate viewer/analyst tokens, a persistent case database and operator-controlled trust-anchor export. Exact single-reference Shapley values are computed for one flagged example per detailed fixture. The model laboratory reports synthetic event metrics and episode recall. No real-market claims.

## 08 · Repository navigation

| Area | Source / documentation |
|---|---|
| Market simulator and order book | [exchange.py](marketsentinel/exchange.py) |
| Cryptographic ingestion | [security.py](marketsentinel/security.py) |
| Feature-based model inference | [detection.py](marketsentinel/detection.py) |
| Processing and incident correlation | [pipeline.py](marketsentinel/pipeline.py) |
| Browser interface and analytics | [frontend/](frontend/) |
| Verification and benchmarks | [tests/](tests/) · [benchmarks/](benchmarks/) |
| Visual assets and system design | [docs/](docs/) |
| Build and publication | [.github/workflows/](.github/workflows/) |

## 09 · Engineering evidence & scope

[CI runs](https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance/actions/workflows/ci.yml) execute regression tests, JavaScript checks, real loopback authorization and persistence tests, replay generation and measured benchmarks. Pages verifies the publicly served release identity against the deployed commit. [Benchmark protocol](docs/benchmark.md) explains latency and throughput boundaries. The [capability matrix](docs/capabilities.md) distinguishes implemented features from production-scale exclusions. Experimental targets are not guaranteed.

**Author: Satender Kumar** · Cybersecurity × AI × Quantitative Trading

If this project is useful, star the repository or contribute reproducible improvements.

## Independent audit evidence and roadmap

Historical verified release: `4fc052ed7c2efb60aa88ad863cc9ccb4beb21105`. The audit recalculated the hybrid detector on 3,840 synthetic held-out observations: recall 85.00%, precision 79.84%, AP 0.8894, F1 0.8234. The standalone historical 1,000-event benchmark took 0.951707629 s (approximately 1,051 events/s), below the 10,000 events/s research target. The 1.10 ms reported p99 is synthetic core-path latency, not end-to-end live market latency. All 24 fixture checkpoint chains were independently checked against included laboratory keys, not independent external identities. These historical results are not guarantees for new builds. [Current public release](https://satenderkumar3024.github.io/marketsentinel-ai-surveillance/release.json) · [Chromium workflow and screenshots](.github/workflows/visual.yml) · [Local token configuration](docs/local-casebook.md).

Roadmap: improve throughput and model generalization on authorized representative data, maintain browser evidence for every release, and independently anchor evidence. Do not connect the laboratory to a live exchange or use it as proof of misconduct.
