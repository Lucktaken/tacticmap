# Frozen descriptive models

`fitted_models.json` is the exact frozen training export used in the primary evaluation. It contains provider-specific transformations, fitted hierarchy, medoids, observation keys, rejection thresholds, protocol hashes and comparator/ablation objects. Its SHA-256 must equal `reports/evaluation_lock.json`'s model hash. It is a derived fitted object, not raw provider events.

The `predict` CLI uses `artifacts/model/models.json` after a local training run and falls back to this committed copy when no local fit exists. Both full hierarchical models select two groups. Indices are provider-specific and have no universal tactical-school meaning. The 99th-percentile support threshold is fixed from training; unsupported observations remain unassigned.

Do not modify this export to fit expected coach positions. Reproduction should recover its bytes from the pinned raw inputs and protocol. Any future model revision requires a new version and new evaluation protocol rather than overwriting the frozen result.
