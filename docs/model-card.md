# Model card · hybrid-1

**Purpose:** demonstrate explainable detection on synthetic market events, not detect actual wrongdoing.

- Isolation Forest: 64 trees, fit on normal training rows; negative score samples scaled using validation 5th/95th percentiles, clipped to [0,1].
- GradientBoostingClassifier: 80 trees, depth 2, supervised binary injected-condition target.
- Rules: four deterministic observable indicators. Output is 1 if any fires.
- Hybrid score = 0.30 isolation + 0.50 boosting + 0.20 rules. These are design weights, not probabilities or calibrated risk.
- Threshold selected by maximum validation F1 over 29 values from 0.2 to 0.9. Test scores never select the release threshold. Slider is explicitly exploratory.

Separate seeded sessions represent train, validation and test batches (960 events each). Each batch resets book and account history for each scenario. Seeds are disjoint; synthetic event time restarts per session. No random row-level split. The synthetic generator family is shared and can be learned; no external validity or true chronological market generalization is claimed.

Six features: event quantity, recent account cancellation fraction, recent account activity count, absolute depth imbalance, spread in ticks, recent account execution fraction. Window is the last 30 accepted events, including current event. No future data or scenario labels in features. Feature reference effects substitute one feature with the training-normal median; not SHAP and not causal.

Metrics: precision, recall, F1, FPR, confusion matrix and average precision (non-interpolated summary of PR curve). These are **event-level** on held-out synthetic sessions. No incident-level precision, actual market accuracy, legal compliance, calibrated probability, drift guarantee or performance target is asserted.

References: [Isolation Forest API](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html), [Gradient boosting API](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.GradientBoostingClassifier.html), [average precision API](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html).
