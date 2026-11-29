"""Strengths: where Olist's revenue is working better than expected (S1-S6)."""

import pandas as pd

from fde_agent.context import Context, Section, Tables, pct, table


def installments(t: Tables, delivered: pd.DataFrame) -> pd.DataFrame:
    """Order value by number of payment installments."""
    inst = t.payments.groupby("order_id")["payment_installments"].max()
    d = delivered.merge(inst, on="order_id")
    band = pd.cut(
        d["payment_installments"],
        [0, 1, 3, 6, 10, 24],
        labels=["1", "2-3", "4-6", "7-10", "11+"],
    )
    out = d.groupby(band, observed=True).agg(
        orders=("order_id", "size"), aov=("price", "mean"), revenue=("price", "sum")
    )
    out["revenue_share"] = out["revenue"] / out["revenue"].sum()
    return out


def category_growth(items: pd.DataFrame, min_2018: float = 200_000) -> pd.DataFrame:
    """Jan-Aug 2018 vs Jan-Aug 2017 revenue, for categories with R$200k+ in 2018."""
    i = items[items["month_of_year"] <= 8]
    g = i.pivot_table(
        index="category", columns="year", values="price", aggfunc="sum", fill_value=0.0
    )
    g = g[g[2018] >= min_2018]
    g["growth"] = g[2018] / g[2017] - 1
    return g.sort_values("growth", ascending=False)


def quarterly_revenue(delivered: pd.DataFrame) -> pd.Series:
    return delivered.groupby("quarter")["price"].sum()


def top_seller_bands(sellers: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """For each trait band: how many sellers, and what share are top-10% sellers."""
    edges = {
        "months_active": [0, 3, 6, 12, 18, float("inf")],
        "categories": [0, 1, 2, 3, 5, float("inf")],
        "avg_price": [0, 50, 100, 200, 500, float("inf")],
    }
    out: dict[str, pd.DataFrame] = {}
    for trait, cuts in edges.items():
        band = pd.cut(sellers[trait], cuts)
        out[trait] = sellers.groupby(band, observed=True).agg(
            sellers=("is_top", "size"), pct_top=("is_top", "mean")
        )
    return out


def sections(ctx: Context) -> list[Section]:
    d = ctx.delivered
    early = (d["days_late"] <= -7).mean()
    top = ctx.sellers[ctx.sellers["is_top"]]
    share = top["sales"].sum() / ctx.sellers["sales"].sum()
    bands = top_seller_bands(ctx.sellers)
    return [
        Section(
            "S1",
            "Installments lift order value",
            table(installments(ctx.t, d)),
        ),
        Section(
            "S2",
            "Fastest-growing categories (Jan-Aug 2018 vs Jan-Aug 2017)",
            table(category_growth(ctx.items).head(8)),
        ),
        Section(
            "S3",
            "Remote states spend the most per order",
            table(
                ctx.states.sort_values("aov", ascending=False).head(6)[
                    ["orders", "aov", "aov_vs_avg"]
                ]
            ),
        ),
        Section(
            "S4",
            "Most orders arrive early",
            f"Delivered 7+ days before the estimate: {pct(early)} of orders",
        ),
        Section(
            "S5",
            "Fast 2017 growth, flat in 2018 (2018Q3 = Jul-Aug only)",
            "revenue (R$ thousands)\n" + table(quarterly_revenue(d) / 1000),
        ),
        Section(
            "S6",
            "What top-10% sellers have in common",
            f"Top {len(top):,} of {len(ctx.sellers):,} sellers bring in "
            f"{pct(share)} of sales\n\n"
            f"months_active\n{table(bands['months_active'])}\n\n"
            f"categories sold\n{table(bands['categories'])}\n\n"
            f"avg item price (R$)\n{table(bands['avg_price'])}",
        ),
    ]
