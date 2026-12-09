"""Provider adapters retaining source IDs and explicit observational limits."""

from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import unicodedata

import numpy as np
import pandas as pd


def ascii_name(value: str) -> str:
    return unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()


def coach_name(value: str) -> str:
    text = ascii_name(value)
    for needle, name in [("Guardiola", "Pep Guardiola"), ("Klopp", "Jurgen Klopp"),
                         ("Wenger", "Arsene Wenger"), ("Mourinho", "Jose Mourinho"),
                         ("Alonso", "Xabi Alonso")]:
        if needle in text:
            return name
    return text


def _finish(rows: list[dict], metadata: dict) -> pd.DataFrame:
    frame = pd.DataFrame(rows)
    frame = frame.sort_values(["period", "seconds", "order"], kind="stable").reset_index(drop=True)
    frame["clock"] = 0.0
    offset = 0.0
    for period, idx in frame.groupby("period", sort=True).groups.items():
        frame.loc[idx, "clock"] = frame.loc[idx, "seconds"] + offset
        offset += max(float(frame.loc[idx, "seconds"].max()), 0.0) + 0.001
    frame["match_id"] = metadata["match_id"]
    frame["provider"] = metadata["provider"]
    frame["competition_season"] = metadata["competition_season"]
    frame["date"] = metadata["date"]
    teams = metadata["teams"]
    scores = {t: 0 for t in teams}
    players = {t: 11 for t in teams}
    on_field = {t: set(teams[t].get("lineup_ids", [])) for t in teams}
    substitutions = sorted(metadata.get("substitutions", []), key=lambda s: (s["period"], s["seconds"]))
    substitution_index = 0
    dismissed = set()
    context = []
    for row in frame.to_dict("records"):
        while substitution_index < len(substitutions):
            change = substitutions[substitution_index]
            if (change["period"], change["seconds"]) > (row["period"], row["seconds"]):
                break
            roster = on_field[change["team_id"]]
            roster.discard(change["player_out"])
            roster.add(change["player_in"])
            substitution_index += 1
        team = row["team_id"]
        opponent = next((t for t in teams if t != team), None)
        if team not in teams:
            context.append((np.nan, np.nan, np.nan))
            continue
        context.append((scores[team] - scores[opponent], players[team], players[opponent]))
        if row["goal"]:
            beneficiary = row.get("goal_team_id") or (opponent if row["own_goal"] else team)
            scores[beneficiary] += 1
        identity = (team, row["player_id"])
        if row["red_card"] and identity not in dismissed:
            known_lineup = bool(teams[team].get("lineup_ids"))
            if (row["player_id"] in on_field[team]) if known_lineup else (row["player_id"] not in ["", "0"]):
                players[team] -= 1
                on_field[team].discard(row["player_id"])
            dismissed.add(identity)
    frame[["score_diff", "players_for", "players_against"]] = context
    metadata["reconstructed_score"] = scores
    metadata["score_matches"] = all(scores[t] == teams[t]["final_score"] for t in teams)
    return frame


def wyscout_metadata(raw: Path, country: str, season: str) -> tuple[list[dict], dict[int, dict]]:
    team_names = {t["wyId"]: ascii_name(t["name"]) for t in json.loads((raw / "teams.json").read_text(encoding="utf-8"))}
    coaches = {c["wyId"]: coach_name(c["firstName"] + " " + c["lastName"]) for c in json.loads((raw / "coaches.json").read_text(encoding="utf-8"))}
    matches = json.loads((raw / "extracted" / f"matches_{country}.json").read_text(encoding="utf-8"))
    metadata = []
    for match in matches:
        teams = {}
        substitutions = []
        for key, info in match["teamsData"].items():
            t = str(key)
            teams[t] = {"name": team_names[int(key)], "coach_id": str(info["coachId"]),
                        "coach": coaches.get(info["coachId"], "Unknown"), "home": info["side"] == "home",
                        "lineup_ids": [str(p["playerId"]) for p in info.get("formation", {}).get("lineup", [])],
                        "final_score": info["scoreET"] if match.get("duration") in ["ExtraTime", "Penalties"] else info["score"]}
            changes = info.get("formation", {}).get("substitutions", [])
            if isinstance(changes, list):
                for change in changes:
                    minute = change["minute"]
                    period = 1 if minute <= 45 else 2
                    if match.get("duration") in ["ExtraTime", "Penalties"] and minute > 90:
                        period = 3 if minute <= 105 else 4
                    base_minute = {1: 0, 2: 45, 3: 90, 4: 105}[period]
                    substitutions.append({"team_id": t, "period": period, "seconds": (minute - base_minute) * 60,
                                          "player_out": str(change["playerOut"]), "player_in": str(change["playerIn"])})
        metadata.append({"match_id": "wy_" + str(match["wyId"]), "source_match_id": match["wyId"],
                         "provider": "wyscout", "competition_season": f"{country}_{season}",
                         "date": match["dateutc"][:10], "season": season, "teams": teams, "substitutions": substitutions})
    return sorted(metadata, key=lambda m: (m["date"], m["match_id"])), {m["source_match_id"]: m for m in metadata}


def normalize_wyscout(events: list[dict], metadata: dict) -> pd.DataFrame:
    rows = []
    periods = {"1H": 1, "2H": 2, "E1": 3, "E2": 4, "P": 5}
    scoring_actions = [e for e in events if any(t["id"] == 101 for t in e["tags"]) and
                       (e["eventId"] == 10 or (e["eventId"] == 3 and e["subEventId"] in [33, 35]))]
    scoring_counts = {t: 0 for t in metadata["teams"]}
    for e in events:
        if e["matchPeriod"] == "P":
            continue
        ts = {t["id"] for t in e["tags"]}
        is_shot = e["eventId"] == 10 or (e["eventId"] == 3 and e["subEventId"] in [33, 35])
        if (101 in ts and is_shot) or (102 in ts and e["eventId"] != 9):
            beneficiary = next(t for t in metadata["teams"] if t != str(e["teamId"])) if 102 in ts else str(e["teamId"])
            scoring_counts[beneficiary] += 1
    goal_deficits = {t: max(metadata["teams"][t]["final_score"] - scoring_counts[t], 0) for t in scoring_counts}
    for order, event in enumerate(events):
        if event["matchPeriod"] not in periods or event["matchPeriod"] == "P":
            continue
        tags = {int(t["id"]) for t in event["tags"]}
        kind_id, sub = event["eventId"], event["subEventId"]
        positions = event.get("positions", [])
        start = positions[0] if positions else {}
        end = positions[1] if len(positions) > 1 else start
        restart = kind_id == 3
        kind = {8: "pass", 10: "shot", 1: "duel", 2: "foul", 5: "out", 6: "offside", 9: "keeper", 4: "keeper"}.get(kind_id, "other")
        if kind_id == 7:
            kind = {70: "carry", 71: "clearance", 72: "touch"}.get(sub, "other")
        if restart:
            kind = "shot" if sub in [33, 35] else "pass"
        controlled = (kind in ["pass", "shot", "carry"] or
                      (kind == "touch" and 1801 in tags)) and 1302 not in tags
        goal = ((101 in tags and kind == "shot") or (102 in tags and kind != "keeper"))
        inferred_goal = False
        goal_team_id = ""
        if kind == "keeper" and 101 in tags:
            paired = any(e["matchPeriod"] == event["matchPeriod"] and e["teamId"] != event["teamId"] and
                         abs(e["eventSec"] - event["eventSec"]) <= 30 for e in scoring_actions)
            beneficiary = next(t for t in metadata["teams"] if t != str(event["teamId"]))
            if not paired and goal_deficits[beneficiary] > 0:
                goal = inferred_goal = True
                goal_team_id = beneficiary
                goal_deficits[beneficiary] -= 1
        defensive = (kind_id == 1 and sub == 12) or 1601 in tags or 1401 in tags
        rows.append({"source_event_id": str(event["id"]), "order": order, "period": periods[event["matchPeriod"]],
                     "seconds": float(event["eventSec"]), "team_id": str(event["teamId"]), "player_id": str(event["playerId"]),
                     "kind": kind, "source_kind": event["eventName"] + ":" + str(event.get("subEventName", "")),
                     "x": float(start.get("x", np.nan)), "y": float(start.get("y", np.nan)),
                     "end_x": float(end.get("x", np.nan)), "end_y": float(end.get("y", np.nan)),
                     "controlled": controlled, "accurate": 1801 in tags, "outcome_known": bool(tags & {1801, 1802}),
                     "restart": restart, "restart_type": {30: "corner", 31: "free_kick", 32: "free_kick", 33: "free_kick", 34: "goal_kick", 35: "penalty", 36: "throw_in"}.get(sub, ""),
                     "stoppage": kind in ["foul", "out", "offside"], "goal": goal, "own_goal": 102 in tags,
                     "goal_team_id": goal_team_id, "goal_inferred": inferred_goal,
                     "red_card": bool(tags & {1701, 1703}), "defensive": defensive, "tackle": kind_id == 1 and sub == 12,
                     "interception": 1401 in tags, "pressure": False, "counterpress_labeled": False,
                     "native_open_play_shot": kind == "shot" and not restart, "native_possession": -1})
    # A tagged interception touch may merely deflect the ball out. Confirm it
    # using the next deliberate controlled action before any break in play.
    rows.sort(key=lambda r: (r["period"], r["seconds"], r["order"]))
    for i, row in enumerate(rows):
        if row["kind"] != "touch" or not row["interception"] or row["controlled"]:
            continue
        for following in rows[i + 1:]:
            if following["period"] != row["period"] or following["restart"] or following["stoppage"]:
                break
            if following["controlled"]:
                row["controlled"] = following["team_id"] == row["team_id"]
                break
    return _finish(rows, metadata)


def statsbomb_metadata(raw: Path) -> list[dict]:
    metadata = []
    seen = set()
    for path in sorted((raw / "matches").glob("*.json")):
        if path.name.endswith(".download.json") or path.stem == "9_27":
            continue
        for match in json.loads(path.read_text(encoding="utf-8")):
            if match["match_id"] in seen:
                continue
            seen.add(match["match_id"])
            teams = {}
            for side in ["home", "away"]:
                info = match[side + "_team"]
                managers = info.get("managers", [])
                c = managers[0] if len(managers) == 1 else {}
                teams[str(info[side + "_team_id"])] = {"name": ascii_name(info[side + "_team_name"]),
                    "coach_id": str(c.get("id", "")), "coach": coach_name(c.get("name", "Unknown")),
                    "home": side == "home", "final_score": match[side + "_score"]}
            metadata.append({"match_id": "sb_" + str(match["match_id"]), "source_match_id": match["match_id"],
                "provider": "statsbomb", "competition_season": f"{match['competition']['competition_name']}_{match['season']['season_name']}",
                "date": match["match_date"], "season": match["season"]["season_name"], "teams": teams})
    return sorted(metadata, key=lambda m: (m["date"], m["match_id"]))


def normalize_statsbomb(events: list[dict], metadata: dict) -> pd.DataFrame:
    rows = []
    metadata["substitutions"] = []
    for event in events:
        if event["type"]["name"] == "Starting XI":
            team = str(event["team"]["id"])
            metadata["teams"][team]["lineup_ids"] = [str(p["player"]["id"]) for p in event.get("tactics", {}).get("lineup", [])]
        if event["type"]["name"] == "Substitution":
            hh, mm, ss = event["timestamp"].split(":")
            metadata["substitutions"].append({"team_id": str(event["team"]["id"]), "period": event["period"],
                "seconds": int(hh) * 3600 + int(mm) * 60 + float(ss), "player_out": str(event["player"]["id"]),
                "player_in": str(event["substitution"]["replacement"]["id"])})
    for order, event in enumerate(events):
        if event["period"] > 4:
            continue
        typ = event["type"]["name"]
        raw_kind = {"Pass": "pass", "Shot": "shot", "Carry": "carry", "Ball Recovery": "recovery", "Interception": "interception", "Ball Receipt*": "receipt", "Duel": "duel", "Pressure": "pressure", "Foul Committed": "foul", "Offside": "offside", "Clearance": "clearance", "Out": "out", "Half End": "out"}
        kind = raw_kind.get(typ, "other")
        sub = event.get("ball_recovery" if kind == "recovery" else kind, {})
        pos = event.get("location", [])
        end = sub.get("end_location", pos)
        time_parts = event["timestamp"].split(":")
        seconds = int(time_parts[0]) * 3600 + int(time_parts[1]) * 60 + float(time_parts[2])
        restart_type = event.get("pass", {}).get("type", {}).get("name", "")
        if kind == "shot" and sub.get("type", {}).get("name") in ["Free Kick", "Penalty"]:
            restart_type = sub["type"]["name"]
        restart = restart_type in ["Corner", "Free Kick", "Goal Kick", "Throw-in", "Kick Off"] or (kind == "shot" and sub.get("type", {}).get("name") in ["Free Kick", "Penalty"])
        outcome = sub.get("outcome", {}).get("name", "")
        accurate = (kind == "pass" and not outcome) or (kind == "interception" and outcome in ["Won", "Success", "Success In Play", "Success Out"])
        controlled = kind in ["pass", "shot", "carry"] or (kind == "recovery" and not sub.get("recovery_failure", False)) or (kind == "interception" and outcome in ["Won", "Success", "Success In Play"])
        card = event.get("foul_committed", {}).get("card", {}).get("name", event.get("bad_behaviour", {}).get("card", {}).get("name", ""))
        goal = (kind == "shot" and outcome == "Goal") or typ == "Own Goal Against"
        rows.append({"source_event_id": event["id"], "order": event.get("index", order), "period": event["period"], "seconds": seconds,
            "team_id": str(event.get("team", {}).get("id", "")), "player_id": str(event.get("player", {}).get("id", "")),
            "kind": kind, "source_kind": typ, "x": float(pos[0]) / 1.2 if len(pos) >= 2 else np.nan,
            "y": float(pos[1]) / 0.8 if len(pos) >= 2 else np.nan,
            "end_x": float(end[0]) / 1.2 if len(end) >= 2 else np.nan, "end_y": float(end[1]) / 0.8 if len(end) >= 2 else np.nan,
            "controlled": controlled, "accurate": accurate, "outcome_known": kind == "pass", "restart": restart,
            "restart_type": restart_type.lower().replace(" ", "_").replace("-", "_"),
            "stoppage": (kind in ["out", "offside"] or (kind == "foul" and not event.get("foul_committed", {}).get("advantage", False))),
            "goal": goal, "own_goal": typ == "Own Goal Against", "goal_team_id": "", "goal_inferred": False,
            "red_card": card in ["Red Card", "Second Yellow"],
            "defensive": kind == "interception" or (kind == "duel" and sub.get("type", {}).get("name") == "Tackle"),
            "tackle": kind == "duel" and sub.get("type", {}).get("name") == "Tackle", "interception": kind == "interception",
            "pressure": kind == "pressure", "counterpress_labeled": bool(event.get("counterpress", False)),
            "native_open_play_shot": kind == "shot" and sub.get("type", {}).get("name") == "Open Play",
            "native_possession": event.get("possession", -1)})
    return _finish(rows, metadata)
