import json
from pathlib import Path

import numpy as np

from tacticmap.simulation import simulate


def scenario():
    initial = np.asarray([[5, 34]] + [[30 + 3 * i, 10 + 5 * (i % 5)] for i in range(10)], dtype=float)
    return {"initial": initial, "velocities": np.zeros_like(initial), "carrier_start": np.asarray([55., 30.]),
            "carrier_velocity": np.asarray([1., 0.]), "goal_x": 0., "goalkeeper": 0}


def protocol():
    return json.loads((Path(__file__).parents[1] / "configs/simulation_protocol.json").read_text(encoding="utf-8"))


def test_movement_controls_preserve_bounds_and_do_not_assign_keeper_to_press():
    s, p = scenario(), protocol()
    result = simulate(s, 5, .5, p)
    assert result.shape == (26, 11, 2)
    assert (result >= 0).all() and (result[..., 0] <= 105).all() and (result[..., 1] <= 68).all()
    assert np.allclose(result[:, 0], s["initial"][0])
    speed = np.linalg.norm(np.diff(result, axis=0), axis=-1) / p["step_seconds"]
    assert speed.max() <= p["maximum_speed_m_s"] + 1e-8


def test_counterpress_control_changes_outfield_behavior_under_identical_state():
    s, p = scenario(), protocol()
    retreat = simulate(s, 0, .5, p)
    pressure = simulate(s, 5, .5, p)
    assert np.linalg.norm(retreat[-1, 1:] - pressure[-1, 1:]) > 1
    assert np.allclose(retreat[0], pressure[0])
