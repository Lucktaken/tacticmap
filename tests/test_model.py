import json

import numpy as np
import pandas as pd

from tacticmap.model import assign, fit, transform


def observations():
    return pd.DataFrame({"a": [-2, -1.9, -2.1, -2.2, 2, 1.9, 2.1, 2.2],
                         "b": [-1, -1.1, -.9, -1, 1, 1.1, .9, 1],
                         "match_id": [str(i // 2) for i in range(8)], "team_id": [str(i % 2) for i in range(8)]})


def test_saved_model_preserves_inference_and_flags_unsupported_queries():
    train = observations()
    model, _, _ = fit(train, ["a", "b"], "hierarchical", 2)
    original = json.dumps(model, sort_keys=True)
    loaded = json.loads(original)
    assert np.array_equal(assign(train, model)[0], assign(train, loaded)[0])
    query = pd.DataFrame({"a": [1000, np.nan], "b": [1000, np.nan]})
    labels, distance, accepted = assign(query, loaded)
    assert not accepted.any()
    assert np.isfinite(distance).all()
    assert json.dumps(loaded, sort_keys=True) == original


def test_training_medoids_are_observed_points_and_queries_do_not_refit():
    train = observations()
    model, _, _ = fit(train, ["a", "b"], "kmeans", 2)
    transformed = transform(train, model)
    for prototype in model["prototypes"]:
        assert np.any(np.all(np.isclose(transformed, prototype), axis=1))
    mean_before = np.asarray(model["transform"]["means"]).copy()
    assign(pd.DataFrame({"a": [1e8], "b": [-1e8]}), model)
    assert np.array_equal(mean_before, model["transform"]["means"])
