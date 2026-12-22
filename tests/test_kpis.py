import pytest

pytest.importorskip("pbixray")
from analysis import verify_kpis as v  # noqa: E402


@pytest.fixture(scope="module")
def df():
    return v.load()


def test_kpis(df):
    k = v.kpis(df)
    assert k["total_candidates"] == 19158 and k["job_switchers"] + k["non_switchers"] == 19158
    assert k["job_switchers"] == 4777 and k["switch_pct"] == 24.93 and k["avg_training_hours"] == 65.37


def test_group_counts_add_up(df):
    for col, g in v.insights(df).items():
        if isinstance(g, dict) and all(isinstance(x, dict) and "candidates" in x for x in g.values()):
            assert sum(x["candidates"] for x in g.values()) == len(df), col


def test_main_patterns(df):
    i = v.insights(df)
    rel = i["relevent_experience"]
    assert rel["No relevent experience"]["switch_pct"] > rel["Has relevent experience"]["switch_pct"]
    q = list(i["city_development_index_quartile"].values())
    assert q[0]["switch_pct"] > 2 * q[-1]["switch_pct"]          # least-developed cities switch far more
    assert i["correlation_with_target"]["city_development_index"] < -0.3
    assert abs(i["correlation_with_target"]["training_hours"]) < 0.05
    u = i["unknown_company_info"]
    assert u["switch_pct"] > 1.5 * u["known_switch_pct"]          # missing company info is itself a signal
