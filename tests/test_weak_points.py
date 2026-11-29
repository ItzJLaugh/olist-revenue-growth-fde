import pandas as pd

from fde_agent.weak_points import lateness_vs_review, repeat_purchase, seller_churn


def test_repeat_purchase_counts_people_not_orders() -> None:
    delivered = pd.DataFrame(
        {
            "customer_unique_id": ["ana", "ana", "bia", "caio"],
            "order_id": ["o1", "o2", "o3", "o4"],
            "price": [50.0, 50.0, 100.0, 300.0],
        }
    )
    rate, revenue_share = repeat_purchase(delivered)
    assert rate == 1 / 3  # only ana came back
    assert revenue_share == 100 / 500


def m(month: str) -> pd.Period:
    return pd.Period(month, "M")


def test_seller_churn_uses_last_sale_month() -> None:
    sellers = pd.DataFrame(
        {
            "first_month": [m("2017-03"), m("2017-06"), m("2018-02")],
            "last_month": [m("2018-08"), m("2017-06"), m("2018-02")],
        }
    )
    old, stopped, one_month = seller_churn(sellers)
    assert old == 2  # third seller started in 2018
    assert stopped == 1  # second seller's last sale was 2017-06
    assert one_month == 2 / 3


def test_lateness_buckets_split_at_day_zero() -> None:
    delivered = pd.DataFrame(
        {
            "order_id": ["early", "on_day", "late"],
            "days_late": [-10, 0, 5],
            "review_score": [5.0, 4.0, 1.0],
            "low_review": [0.0, 0.0, 1.0],
            "price": [10.0, 20.0, 30.0],
        }
    )
    t = lateness_vs_review(delivered)
    assert list(t.index) == ["7+ early", "0-7 early", "4-7 late"]
    assert t.loc["4-7 late", "pct_low"] == 1.0
