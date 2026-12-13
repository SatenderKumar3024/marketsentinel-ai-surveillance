# Benchmark protocol

Run `python -m marketsentinel build` and inspect `site/data.json`: each event has measured `latency_ms`, plus build duration and Python/platform metadata. Browser reports empirical nearest-rank p95/p99 for events replayed so far. Build time includes training, inference, evidence and serialization preparation.

For a standalone timing experiment run `python benchmarks/measure.py` from the repository root after installing dependencies. It records host platform, CPU count, fixture size, total throughput (including simulation, signatures and ledger), and path latency. No claimed 10,000 events/s or 100 ms p99 until measured. Load scenario has more events, not a concurrent stress test.

Detailed builds include exact single-reference Shapley enrichment for one flagged event per fixture, outside the core path timer. Standalone throughput benchmark runs the core pipeline without this optional enrichment; it includes simulation, signatures, correlation, ledger and ordinary local feature explanations. No claim of live exchange latency.
