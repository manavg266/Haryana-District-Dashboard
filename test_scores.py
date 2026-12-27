import pandas as pd
import pytest

from make_data import make
from scores import add_scores, gaps, grid, load, outlook

IND, DF = load()


def one(values, better, floor, target, checked=None):
    q = [f"2025 Q{i}" for i in (1, 2, 3, 4)] + ["2026 Q1"]
    return pd.DataFrame({"district": "A", "agenda": "X", "indicator": "i", "unit": "%", "division": "D", "quarter": q,
                         "reported": values, "checked": checked or [None] * 5, "better": better, "floor": floor, "target": target})


def test_score_runs_from_floor_to_target_both_ways():
    assert add_scores(one([0, 50, 100, 120, -5], "higher", 0, 100))["score"].tolist() == [0, 50, 100, 100, 0]
    assert add_scores(one([40, 20, 0, 0, 0], "lower", 40, 0))["score"].tolist()[:3] == [0, 50, 100]


@pytest.mark.parametrize("values,better,target,want", [
    ([50, 0, 0, 0, 80], "higher", 100, "On course"), ([50, 0, 0, 0, 60], "higher", 100, "Too slow"),
    ([50, 0, 0, 0, 40], "higher", 100, "Slipping"), ([50, 0, 0, 0, 49], "higher", 100, "Too slow"),
    ([50, 0, 0, 0, 100], "higher", 100, "Target met"),
    ([30, 0, 0, 0, 35], "lower", 10, "Slipping"), ([30, 0, 0, 0, 20], "lower", 10, "On course")])
def test_status(values, better, target, want):
    floor = 0 if better == "higher" else 60
    assert outlook(add_scores(one(values, better, floor, target)), "2026 Q1")["status"].iloc[0] == want


def test_field_check_replaces_the_reported_value():
    d = one([90] * 5, "higher", 0, 100, [None] * 4 + [70])
    assert add_scores(d)["value"].iloc[-1] == 70 and add_scores(d, "reported")["value"].iloc[-1] == 90
    assert gaps(d.assign(checked=pd.to_numeric(d["checked"])), "2026 Q1")["gap"].iloc[0] == 20


def test_data_is_complete_and_repeatable():
    assert len(DF) == 23 * 28 * 8 and not DF["reported"].isna().any()
    assert make()[0].equals(make()[0])
    g = grid(add_scores(DF), "2026 Q4")
    assert g.index[0] == "Ambala"  # the demo is set up this way
    assert g.shape == (23, 13) and g.min().min() >= 0 and g.max().max() <= 100
