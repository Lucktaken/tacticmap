import numpy as np

from tacticmap.evaluate import axes, ranking


def test_identification_ties_are_not_counted_as_full_success():
    distances = np.asarray([[0.0, 0.0, 2.0], [1.0, 2.0, 0.0]])
    ranks, top = ranking(distances, 0)
    assert np.allclose(ranks, [1.5, 2.0])
    assert np.allclose(top, [.5, 0])


def test_missing_axis_component_does_not_silently_change_weights():
    reference = {"components": ["a", "b"], "means": [0, 0], "scale": [1, 1], "transition_cutoff": 0, "defense_cutoff": 50}
    attack, defense = axes({"a": np.nan, "b": 1, "defensive_activity_height": 60}, reference)
    assert np.isnan(attack) and defense == 10
