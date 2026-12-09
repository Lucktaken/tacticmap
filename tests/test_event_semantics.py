import pandas as pd
import pytest

from tacticmap.events import normalize_statsbomb, normalize_wyscout
from tacticmap.possessions import reconstruct
from tacticmap.features import sufficient_statistics


def metadata(provider="wyscout"):
    return {"match_id": "test", "provider": provider, "competition_season": "test_2020", "date": "2020-01-01", "season": "2020",
            "teams": {"1": {"name": "A", "coach": "A", "coach_id": "1", "home": True, "final_score": 0},
                      "2": {"name": "B", "coach": "B", "coach_id": "2", "home": False, "final_score": 0}}}


def wy(i, sec, team, kind=8, sub=85, x=40, end_x=50, tags=(1801,), period="1H"):
    return {"id": i, "eventId": kind, "subEventId": sub, "eventName": "Pass" if kind == 8 else "Other",
            "subEventName": "sample", "tags": [{"id": t} for t in tags], "playerId": i, "teamId": team,
            "positions": [{"x": x, "y": 50}, {"x": end_x, "y": 50}], "matchPeriod": period, "eventSec": sec}


def test_contested_duels_do_not_manufacture_recoveries():
    events = [wy(1, 0, 1), wy(2, 1, 2, 1, 12, tags=(703,)),
              wy(3, 1, 1, 1, 11, tags=(701,)), wy(4, 3, 1), wy(5, 8, 2)]
    frame, possessions = reconstruct(normalize_wyscout(events, metadata()))
    assert [p["team_id"] for p in possessions] == ["1", "2"]
    assert [p["recovery"] for p in possessions] == [False, True]
    assert frame.loc[frame.source_event_id.eq("2"), "controlled"].item() is False


def test_restart_and_period_boundary_are_not_recoveries():
    events = [wy(1, 44, 1), wy(2, 45, 2, 3, 36), wy(3, 48, 2), wy(4, 1, 1, period="2H")]
    frame, possessions = reconstruct(normalize_wyscout(events, metadata()))
    assert not any(p["recovery"] for p in possessions)
    assert frame.clock.is_monotonic_increasing
    assert len({frame.loc[i, "period"] for p in possessions for i in p["controlled_indices"] if p["period"] == 1}) == 1


def test_live_recovery_after_corner_leaves_set_piece_phase():
    events = [wy(1, 1, 1, 3, 30), wy(2, 2, 1), wy(3, 4, 2), wy(4, 6, 2)]
    frame, possessions = reconstruct(normalize_wyscout(events, metadata()))
    assert possessions[0]["set_piece"]
    assert possessions[1]["recovery"] and not possessions[1]["set_piece"]
    assert frame.loc[frame.source_event_id.eq("3"), "open_play"].item()


def test_exact_ten_second_boundary_and_shot_denominators():
    events = [wy(1, 0, 1), wy(2, 1, 2, x=40), wy(3, 11, 2, x=70),
              wy(4, 11, 2, 10, 100, x=80, tags=(1802,)), wy(5, 14, 1, x=80),
              wy(6, 16, 1, 10, 100, x=85, tags=(1802,))]
    meta = metadata()
    frame, possessions = reconstruct(normalize_wyscout(events, meta))
    a, b = sufficient_statistics(frame, possessions, meta)
    assert b["eligible_recoveries"] == 1
    assert b["quick_progressions_10"] == 1 and b["quick_progressions_5"] == 0
    assert b["transition_shot_share"] == 1.0
    assert a["recoveries"] == 1 and a["eligible_recoveries"] == 0
    assert a["recovery_to_shot_rate"] == 1.0
    assert pd.isna(a["quick_progression_rate"])


def test_goal_on_shot_and_goalkeeper_event_is_counted_once():
    events = [wy(1, 3, 1, 10, 100, x=90, tags=(101,)), wy(2, 4, 2, 9, 90, x=10, tags=(101,))]
    meta = metadata()
    meta["teams"]["1"]["final_score"] = 1
    frame = normalize_wyscout(events, meta)
    assert frame.goal.sum() == 1 and meta["score_matches"]


def test_statsbomb_failure_and_own_goal_semantics():
    meta = metadata("statsbomb")
    meta["teams"]["2"]["final_score"] = 1
    base = {"period": 1, "timestamp": "00:00:01.000", "team": {"id": 1}, "location": [24, 40]}
    events = [{**base, "id": "r", "index": 1, "type": {"name": "Ball Recovery"}, "ball_recovery": {"recovery_failure": True}},
              {**base, "id": "g", "index": 2, "type": {"name": "Own Goal Against"}}]
    frame = normalize_statsbomb(events, meta)
    assert not frame.loc[frame.source_event_id.eq("r"), "controlled"].item()
    assert frame.x.iloc[0] == pytest.approx(20)
    assert frame.y.iloc[0] == pytest.approx(50)
    assert meta["score_matches"]


def test_unpaired_keeper_goal_tag_recovers_score_without_inventing_shot():
    meta = metadata()
    meta["teams"]["1"]["final_score"] = 1
    frame = normalize_wyscout([wy(1, 10, 2, 9, 91, x=10, tags=(101, 1802))], meta)
    assert meta["score_matches"]
    assert frame.goal_inferred.sum() == 1
    assert not frame.kind.eq("shot").any()


def test_bench_red_card_does_not_reduce_on_field_player_count():
    meta = metadata()
    meta["teams"]["1"]["lineup_ids"] = ["1", "2", "3"]
    events = [wy(99, 1, 1, 2, 20, tags=(1701,)), wy(1, 2, 1),
              wy(2, 3, 1, 2, 20, tags=(1703,)), wy(3, 4, 1)]
    frame = normalize_wyscout(events, meta)
    assert frame.loc[frame.source_event_id.eq("1"), "players_for"].item() == 11
    assert frame.loc[frame.source_event_id.eq("3"), "players_for"].item() == 10


def test_delayed_keeper_copy_does_not_duplicate_an_already_recorded_goal():
    meta = metadata()
    meta["teams"]["1"]["final_score"] = 1
    frame = normalize_wyscout([wy(1, 10, 1, 10, 100, x=90, tags=(101,)),
                               wy(2, 20, 2, 9, 91, x=10, tags=(101,))], meta)
    assert meta["score_matches"] and frame.goal.sum() == 1
    assert frame.goal_inferred.sum() == 0


def test_plain_touch_is_not_assumed_to_be_a_controlled_recovery():
    events = [wy(1, 0, 1), wy(2, 1, 2, 7, 72, x=95, tags=()), wy(3, 3, 1)]
    frame, possessions = reconstruct(normalize_wyscout(events, metadata()))
    assert len(possessions) == 1 and not possessions[0]["recovery"]
    assert not frame.loc[frame.source_event_id.eq("2"), "controlled"].item()


def test_center_kickoff_is_excluded_and_flagged_without_a_false_recovery():
    frame, possessions = reconstruct(normalize_wyscout([wy(1, 0, 1, x=50), wy(2, 3, 1, x=40)], metadata()))
    assert frame.loc[0, "restart_inferred"] and not frame.loc[0, "open_play"]
    assert frame.loc[1, "open_play"] and not possessions[0]["recovery"]


def test_direct_free_kick_rebound_remains_in_set_piece_possession():
    meta = metadata("statsbomb")
    base = {"period": 1, "team": {"id": 1}, "location": [100, 40]}
    events = [{**base, "id": "a", "index": 1, "timestamp": "00:00:01.000", "type": {"name": "Shot"},
               "shot": {"type": {"name": "Free Kick"}, "outcome": {"name": "Saved"}}},
              {**base, "id": "b", "index": 2, "timestamp": "00:00:03.000", "type": {"name": "Shot"},
               "shot": {"type": {"name": "Open Play"}, "outcome": {"name": "Saved"}}}]
    frame, possessions = reconstruct(normalize_statsbomb(events, meta))
    assert possessions[0]["set_piece"] and not frame.open_play.any()


def test_interception_deflection_out_is_not_control_but_followup_pass_confirms_it():
    deflection = [wy(1, 0, 1), wy(2, 1, 2, 7, 72, x=94, tags=(1401,)), wy(3, 2, 1, 5, 50, tags=())]
    frame, possessions = reconstruct(normalize_wyscout(deflection, metadata()))
    assert not frame.loc[frame.source_event_id.eq("2"), "controlled"].item()
    assert len(possessions) == 1
    confirmed = [wy(1, 0, 1), wy(2, 1, 2, 7, 72, x=40, tags=(1401,)), wy(3, 3, 2)]
    frame, possessions = reconstruct(normalize_wyscout(confirmed, metadata()))
    assert frame.loc[frame.source_event_id.eq("2"), "controlled"].item()
    assert possessions[1]["recovery"] and possessions[1]["start"] == 1
