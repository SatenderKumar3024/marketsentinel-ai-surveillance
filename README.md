<div align="center">

# MarketSentinel

### AI Market Surveillance · Financial Cybersecurity · Quantitative Intelligence

**An executable synthetic trading-security laboratory — from signed market events to explainable investigation.**

[![Verification](https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance/actions/workflows/ci.yml/badge.svg)](https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance/actions/workflows/ci.yml)
![Python 3.11–3.12](https://img.shields.io/badge/Python-3.11%20%7C%203.12-3776AB)
![Synthetic only](https://img.shields.io/badge/Data-Synthetic-0D9488)
![Models](https://img.shields.io/badge/ML-Isolation%20Forest%20%2B%20Gradient%20Boosting-7C3AED)

[Architecture](docs/architecture.md) · [Model card](docs/model-card.md) · [Threat model](docs/threat-model.md) · [Dataset](docs/dataset.md) · [Benchmark](docs/benchmark.md) · [Demo walkthrough](docs/demo-storyboard.md)

</div>

> **Research portfolio, not a live surveillance or trading service.** Every quote, account and abnormal condition is synthetic. Scores are not calibrated probabilities or proof of manipulation. No broker connectivity or production compliance claim.

[![MarketSentinel architecture](docs/assets/architecture.svg)](docs/assets/architecture.svg)

## 01 · Why MarketSentinel?

Electronic market surveillance combines microstructure reconstruction, trustworthy event processing, statistical anomaly detection and human review. MarketSentinel connects these disciplines in a reproducible local lab instead of disconnected dashboard mockups.

## 02 · Run the application

Python 3.11 or 3.12:

~~~bash
git clone https://github.com/SatenderKumar3024/marketsentinel-ai-surveillance.git
cd marketsentinel-ai-surveillance
python -m venv .venv
# Activate the virtual environment using your shell.
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m marketsentinel serve
~~~

Open **http://127.0.0.1:8000**. The initial build trains the models and generates replay data. The local server can also execute fresh seeded inference from the interface.

For static replay: `python -m marketsentinel build`, then serve the generated site with `python -m http.server 8000 --bind 127.0.0.1 --directory site`. Docker: `docker compose up --build` (static replay).

GitHub Actions generates replay artifacts on successful verification runs. A Pages workflow publishes the static replay if Pages is configured. GitHub Pages does not run the Python API.

## 03 · Intelligence modules

| Layer | Executable behaviour |
|---|---|
| Market intelligence | Reproducible orders, modifications, cancels, referenced executions; integer-tick order-book depth |
| Data security | Ed25519 producer verification, strict schema, duplicate and sequence-gap rejection |
| AI detection | Trained Isolation Forest and gradient boosting, rule engine, validation-selected hybrid threshold |
| Explainability | Reference substitution effects and observable triggered indicators |
| Incident response | Account/category correlation, event-linked evidence, analyst disposition and export |
| Evidence integrity | SHA-256 linked records, separately signed checkpoint, tamper test |
| Model laboratory | Held-out precision, recall, F1, average precision, confusion matrix and threshold exploration |
| Performance | Measured path latency and reproducible throughput benchmark |

## 04 · Interactive command centre

Seven functional sections: simulation overview, order book, detection pipeline, investigation, data integrity, model laboratory and architecture. Select one of eight defensive fixture scenarios, three synthetic instruments, then play, pause, step or replay. The score chart is derived from actual recorded inference. The browser verifies fixture hashes and, when supported, Ed25519 signatures.

## 05 · Hybrid scoring

`score = 0.30 × normalized isolation + 0.50 × boosting score + 0.20 × rule flag`

Train/validation/test use disjoint seeded sessions (960 events each). Threshold selection uses validation only. The held-out laboratory compares the detectors and computes metrics from predictions. No prewritten accuracy numbers or benchmark claims.

## 06 · Repository map

~~~text
marketsentinel-ai-surveillance/
├── marketsentinel/    # exchange, ingestion, models, pipeline, server
├── frontend/         # dashboard, replay, visual architecture
├── tests/            # functional regression suite
├── benchmarks/       # measured local performance
├── docs/             # architecture, evidence, model & dataset documentation
├── .github/workflows/# CI and static deployment
├── Dockerfile
└── docker-compose.yml
~~~

## 07 · Boundaries that matter

The lab is not a full matching engine or live surveillance service. It has no external feeds, real-world manipulation strategies, real identities, production authentication/RBAC, durable analyst case store, SHAP or empirical real-market validation. The static site replays backend-generated inference; only the local server supports fresh inference. The independently signed checkpoint is not independent external storage. See the [threat model](docs/threat-model.md) and [model card](docs/model-card.md).

## 08 · Engineering verification

Run the automated tests and [benchmark protocol](docs/benchmark.md). CI status reflects executed checks, not a production certification.

**Author: Satender Kumar** · Cybersecurity × AI × Quantitative Trading

If this research lab is useful, consider starring the repository or contributing reproducible improvements.
