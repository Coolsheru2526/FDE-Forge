"""Day 9: the Store Performance Dashboard (Streamlit).

Run from the repo folder:   python -m streamlit run app/dashboard.py
Streamlit runs this whole file again from the top after every click.
"""
import sys
from datetime import date
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so "src" and "app" import

from app.api_client import StoreApi, reply_text  # noqa: E402
from app.feedback import feedback_summary, load_feedback  # noqa: E402
from app.flow import api_status_line  # noqa: E402
from src.charts import bar, line  # noqa: E402
from src.dashboard_data import (  # noqa: E402
    ALL_STORES, add_to_shortlist, change_vs_last_year, compare_stores,
    filter_sales, kpi_tiles, load_kept, store_card,
)
from src.eda import monthly_trend, weekday_pattern  # noqa: E402

FIRST_DAY, LAST_DAY = date(2013, 1, 1), date(2015, 7, 31)

st.set_page_config(page_title="Store Performance", layout="wide")
st.title("Store Performance Dashboard")
st.caption("Rossmann sample: 62 stores, 1 Jan 2013 to 31 Jul 2015. Open days only.")


# ---- P4 (Guided lab B): load the data once, not on every click ----
@st.cache_data
def get_data():
    return load_kept()


kept = get_data()

# ---- B3 (Challenge B): the dashboard talks to the assistant only through the API ----
api = StoreApi.from_env()
st.sidebar.caption(api_status_line(api))

# ---- P5 (Guided lab B): the manager picks a store and dates in the sidebar ----
stores = [ALL_STORES] + sorted(int(s) for s in kept["Store"].unique())
store = st.sidebar.selectbox("Store", stores, key="store")
dates = st.sidebar.date_input("Dates", (date(2015, 1, 1), LAST_DAY),
                              min_value=FIRST_DAY, max_value=LAST_DAY, key="dates")
if len(dates) != 2:
    st.info("Pick an end date too.")
    st.stop()
view = filter_sales(kept, store, dates[0], dates[1])
if view.empty:
    st.warning("No open days in these dates. Pick other dates.")
    st.stop()

# ---- P1 (Guided lab A): four KPI tiles in one row ----
st.subheader(f"{'All stores' if store == ALL_STORES else f'Store {store}'}: key numbers")
tiles = kpi_tiles(view)
last_month = view["Date"].max().strftime("%Y-%m")
own_rows = kept if store == ALL_STORES else kept[kept["Store"] == store]
change = change_vs_last_year(own_rows, last_month)
same_month_last_year = f"{int(last_month[:4]) - 1}{last_month[4:]}"
cols = st.columns(4)
cols[0].metric("Sales per day (EUR)", f"{tiles['Sales per day']:,}",
               delta=None if change is None else f"{change}% vs {same_month_last_year}")
cols[1].metric("Customers per day", f"{tiles['Customers per day']:,}")
cols[2].metric("Sales per customer (EUR)", f"{tiles['Sales per customer']:.2f}")
cols[3].metric("Open store-days", f"{tiles['Store-days']:,}")

# ---- P2 (Guided lab A): sales trend, one point per month ----
trend = line(monthly_trend(view), "Month", "AvgSales", "Average sales per store-day, by month")
trend.update_layout(xaxis_title="Month", yaxis_title="Sales per store-day (EUR)")
st.plotly_chart(trend, use_container_width=True)

# ---- P3 (Guided lab A): which weekdays sell most ----
days = bar(weekday_pattern(view), "Day", "AvgSales", "Average sales by day of the week")
days.update_layout(xaxis_title="Day of the week", yaxis_title="Sales per store-day (EUR)")
st.plotly_chart(days, use_container_width=True)

# ---- P6 (Guided lab B): drill-down card and a shortlist that survives clicks ----
if "shortlist" not in st.session_state:
    st.session_state["shortlist"] = []
if store != ALL_STORES:
    st.subheader(f"Store {store}: facts")
    card = store_card(kept, store)
    st.table({"Fact": list(card), "Value": list(card.values())})
    if st.button("Add to shortlist"):
        st.session_state["shortlist"] = add_to_shortlist(st.session_state["shortlist"], store)
if st.session_state["shortlist"]:
    st.subheader("Shortlist: compare stores (all dates)")
    st.dataframe(compare_stores(kept, st.session_state["shortlist"]), hide_index=True)

# ---- F4 (Challenge): what managers think of the chat answers ----
st.subheader("Chat answers: feedback so far")
summary = feedback_summary(load_feedback())
fcols = st.columns(3)
fcols[0].metric("Answers rated", summary["Answers rated"])
fcols[1].metric("Helpful", summary["Helpful"])
fcols[2].metric("Helpful %", "no ratings yet" if summary["Helpful %"] is None else f"{summary['Helpful %']}%")

# ---- B3 (Challenge B): ask the assistant from the dashboard, through the API ----
st.subheader("Ask the assistant")
question = st.text_input("Your question", key="ask")
if st.button("Ask", key="ask_btn") and question:
    st.markdown(reply_text(api, question))
