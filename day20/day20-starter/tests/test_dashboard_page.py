"""Day 9 acceptance tests: the dashboard page itself (p1-p6, f4). Do not change.

Streamlit's AppTest runs app/dashboard.py with no browser and lets the test click.
If streamlit is not installed, these tests are skipped.
"""
from datetime import date

import pytest

st_testing = pytest.importorskip("streamlit.testing.v1")

pytestmark = pytest.mark.filterwarnings("ignore")


def run_page():
    at = st_testing.AppTest.from_file("../app/dashboard.py", default_timeout=60)
    at.run()
    assert not at.exception, at.exception
    return at


def test_p1_four_kpi_tiles():
    at = run_page()
    labels = [m.label for m in at.metric][:4]
    assert labels == ["Sales per day (EUR)", "Customers per day", "Sales per customer (EUR)", "Open store-days"]
    assert at.metric[0].value == "7,497"
    assert at.metric[3].value == "11,197"


def test_p2_p3_two_charts():
    at = run_page()
    assert len(at.get("plotly_chart")) == 2


def test_p5_sidebar_store_and_dates():
    at = run_page()
    at.sidebar.selectbox(key="store").set_value(1).run()
    at.sidebar.date_input(key="dates").set_value((date(2015, 7, 1), date(2015, 7, 31))).run()
    assert not at.exception
    assert at.metric[0].value == "4,491" and at.metric[3].value == "27"
    assert "-1.1%" in at.metric[0].delta


def test_p6_shortlist_survives_clicks():
    at = run_page()
    at.sidebar.selectbox(key="store").set_value(262).run()
    at.button[0].click().run()
    at.sidebar.selectbox(key="store").set_value(1).run()
    at.button[0].click().run()
    assert at.session_state["shortlist"] == [262, 1]
    assert len(at.dataframe) == 1


def test_f4_feedback_tile():
    at = run_page()
    labels = [m.label for m in at.metric]
    assert labels[-3:] == ["Answers rated", "Helpful", "Helpful %"]
