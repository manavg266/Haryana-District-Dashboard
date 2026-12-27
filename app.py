import pandas as pd
import streamlit as st

from scores import add_scores, gaps, grid, load, outlook

st.set_page_config(page_title="Haryana District Dashboard", layout="wide")
st.title("Haryana District Dashboard")
st.warning("Sample numbers only. The district names are real, but every number and action is made up. "
           "These are not the real results of any district.")

ind, raw = load()
quarters = sorted(raw["quarter"].unique())
quarter = st.sidebar.selectbox("Quarter", quarters[4:], len(quarters) - 5)
basis = st.sidebar.radio("Use", ["Field-checked figures", "Reported figures"])
kinds = st.sidebar.multiselect("Division", sorted(raw["division"].unique()), sorted(raw["division"].unique()))
if not kinds:
    st.info("Choose at least one division.")
    st.stop()
df = add_scores(raw[raw["division"].isin(kinds)], "checked" if basis.startswith("Field") else "reported")
table, ahead = grid(df, quarter), outlook(df, quarter)
agendas = list(dict.fromkeys(ind["agenda"]))


def shade(v):
    return f"background-color: rgba(10, 92, 255, {v / 100 * .6:.2f})"


tabs = st.tabs(["Overview", "District", "Agenda", "Early warnings", "Actions", "Data check"])
with tabs[0]:
    means = table[agendas].mean().sort_values()
    st.subheader(f"{means.index[0]} needs the most help in this sample")
    st.write("Scores run from 0 at the starting floor to 100 at the target. Darker is better.")
    st.dataframe(table.style.format("{:.0f}").map(shade))
with tabs[1]:
    d = st.selectbox("District", sorted(table.index))
    kind = raw.loc[raw["district"] == d, "division"].iloc[0]
    peers = table.loc[[x for x in table.index if x != d and raw.loc[raw["district"] == x, "division"].iloc[0] == kind]]
    st.metric("Overall score", f"{table.loc[d, 'Overall']:.0f}", f"{table.loc[d, 'Overall'] - peers['Overall'].mean():+.0f} against the rest of its division")
    st.bar_chart(pd.DataFrame({d: table.loc[d, agendas], f"Rest of {kind} division": peers[agendas].mean()}), stack=False)
    st.dataframe(ahead[ahead["district"] == d][["agenda", "indicator", "value", "year_ago", "target", "status"]], hide_index=True)
with tabs[2]:
    i = st.selectbox("Indicator", ind["indicator"])
    part = df[df["indicator"] == i]
    row = ind[ind["indicator"] == i].iloc[0]
    st.write(f"Target: {row['target']}{row['unit']}. {row['better'].capitalize()} is better.")
    st.bar_chart(part[part["quarter"] == quarter].set_index("district")["value"])
    st.line_chart(part.groupby("quarter")["value"].mean())
with tabs[3]:
    slip = ahead[ahead["status"] == "Slipping"].sort_values("score")
    st.subheader(f"{len(slip)} of {len(ahead)} results are slipping")
    st.write("These got worse over the last year. The weakest are first.")
    st.dataframe(slip[["district", "agenda", "indicator", "value", "year_ago", "target"]], hide_index=True)
with tabs[4]:
    acts = pd.read_csv("actions.csv")
    acts = acts[acts["district"].isin(table.index)]
    late = (acts["due"] < "2026-12-31") & (acts["status"] != "Done")
    unproved = (acts["status"] == "Done") & (acts["proof"] == "no")
    st.subheader(f"{late.sum()} actions are late, and {unproved.sum()} marked done have no proof")
    st.dataframe(acts.sort_values("due"), hide_index=True)
with tabs[5]:
    g = gaps(raw[raw["division"].isin(kinds)], quarter)
    st.subheader(f"{len(g)} reported figures look better than the field check")
    st.write("A gap can come from timing, definitions or mistakes. Ask before drawing a conclusion.")
    st.dataframe(g[["district", "indicator", "reported", "checked", "gap"]].round(1), hide_index=True)
