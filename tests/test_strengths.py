import pandas as pd

from fde_agent.strengths import category_growth, top_seller_bands


def test_category_growth_compares_jan_aug_only() -> None:
    items = pd.DataFrame(
        {
            "category": ["baby", "baby", "baby", "auto", "auto"],
            "year": [2017, 2018, 2018, 2017, 2018],
            "month_of_year": [3, 3, 11, 5, 5],  # Nov 2018 is outside Jan-Aug
            "price": [100.0, 300.0, 999.0, 100.0, 50.0],
        }
    )
    g = category_growth(items, min_2018=0)
    assert g.loc["baby", "growth"] == 2.0  # 100 → 300, Nov ignored
    assert g.loc["auto", "growth"] == -0.5
    assert list(g.index) == ["baby", "auto"]  # fastest growth first


def test_top_seller_bands_share_of_top_sellers() -> None:
    sellers = pd.DataFrame(
        {
            "months_active": [20.0, 2.0, 1.0, 15.0],
            "categories": [6, 1, 1, 2],
            "avg_price": [600.0, 30.0, 40.0, 150.0],
            "is_top": [True, False, False, False],
        }
    )
    months = top_seller_bands(sellers)["months_active"]
    assert months["sellers"].tolist() == [2, 1, 1]  # (0,3], (12,18], (18,inf]
    assert months["pct_top"].tolist() == [0.0, 0.0, 1.0]
