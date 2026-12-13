# Model card · hybrid-2

Synthetic event classification, never proof of manipulation. The model uses ten causal-at-event-time features: quantity, recent account cancellation fraction, recent account activity count, absolute depth imbalance, spread in ticks, recent account execution fraction, account activity in last five events, sequence gap to prior account event, recent mean account event quantity and recent account add fraction. All windows include only accepted past/current events. No scenario label or future field enters the feature vector.

Isolation Forest (48 trees) is fit on normal training rows. Gradient boosting (120 trees, depth 3) is trained on injected-condition labels. Four transparent deterministic indicators remain a baseline. The validation set scales the forest scores using the 5th and 95th percentiles and selects weights from five predefined candidate blends (including a boosting-only baseline) and threshold from 35 values between 0.10 and 0.95 by maximum validation F1. Test data is used for evaluation only. The chosen weights are published by the actual build.

Train/validation/test each contain 3,840 events across 16 independently seeded sessions (four per scenario). Separate seeds, reset book and account history, no random row split. Synthetic event time resets per session; no external or chronological real-market generalization is claimed.

Reference substitution changes one feature to the training-normal median and measures actual hybrid-score change. This is not SHAP, causal attribution or an additive decomposition. The model laboratory reports precision, recall, F1, FPR, confusion matrix and average precision; all are event-level on held-out synthetic data. The slider changes exploratory test thresholds without fitting.

The generator family is shared and can be learned. No calibrated probabilities, real-market validation, incident-level recall guarantee, regulatory compliance or guaranteed target achievement. See [dataset](dataset.md) and [benchmark](benchmark.md).

References: [Isolation Forest](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html), [Gradient boosting](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.GradientBoostingClassifier.html), [average precision](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html).
