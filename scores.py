"""Scores and early warnings for the dashboard.

Score: 0 at the floor and 100 at the target, so different indicators can be compared.
Status: carries on the last year's pace for one more year.
"""
import numpy as np
import pandas as pd

SMALL = 0.03  # a change under 3% of the floor-to-target range counts as no change


def load(folder="."):
    ind = pd.read_csv(f"{folder}/indicators.csv", keep_default_na=False)
    df = pd.read_csv(f"{folder}/data.csv").merge(ind, on="indicator").merge(
        pd.read_csv(f"{folder}/districts.csv"), on="district")
    return ind, df


def add_scores(df, basis="checked"):
    """Use the field-checked value where there is one, or the reported value."""
    df = df.copy()
    df["value"] = df["checked"].fillna(df["reported"]) if basis == "checked" else df["reported"]
    df["score"] = ((df["value"] - df["floor"]) / (df["target"] - df["floor"]) * 100).clip(0, 100)
    return df


def grid(df, quarter):
    """District by agenda, with the overall average and the weakest district last."""
    g = df[df["quarter"] == quarter].pivot_table(index="district", columns="agenda", values="score", sort=False)
    g.insert(0, "Overall", g.mean(axis=1))
    return g.sort_values("Overall", ascending=False)


def outlook(df, quarter):
    """Where each indicator is heading over the next four quarters."""
    qs = sorted(df["quarter"].unique())
    i = qs.index(quarter)
    if i < 4:
        raise ValueError("The outlook needs a full year of earlier data.")
    key = ["district", "agenda", "indicator"]
    now = df[df["quarter"] == quarter].set_index(key)
    past = df[df["quarter"] == qs[i - 4]].set_index(key)
    out = now[["unit", "better", "target", "value", "score", "division"]].copy()
    out["year_ago"] = past["value"]
    out["change"] = out["value"] - out["year_ago"]
    out["expected"] = out["value"] + out["change"]
    sign = np.where(out["better"] == "higher", 1, -1)
    met = (out["value"] - out["target"]) * sign >= 0
    reach = (out["expected"] - out["target"]) * sign >= 0
    span = (now["target"] - now["floor"]).abs()
    slipping = out["change"] * sign < -SMALL * span  # ignore small wobbles
    out["status"] = np.select([met, slipping, reach], ["Target met", "Slipping", "On course"], "Too slow")
    return out.reset_index()


def gaps(df, quarter, limit=8):
    """Reported figures that look better than the field check, in score points."""
    d = df[(df["quarter"] == quarter) & df["checked"].notna()].copy()
    span = d["target"] - d["floor"]
    d["gap"] = (d["reported"] - d["checked"]) / span * 100
    return d[d["gap"] >= limit].sort_values("gap", ascending=False)
