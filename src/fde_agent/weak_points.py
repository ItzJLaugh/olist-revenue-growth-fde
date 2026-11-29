"""Weak points: where Olist loses revenue (W1-W8)."""

import pandas as pd

from fde_agent.context import Context, Section, Tables, money, pct, table

CHURN_CUTOFF = pd.Period("2018-05", "M")  # no sales Jun-Aug 2018 → seller stopped


def repeat_purchase(delivered: pd.DataFrame) -> tuple[float, float]:
    """(share of customers who bought 2+ times, share of revenue from them)."""
    c = delivered.groupby("customer_unique_id").agg(
        n=("order_id", "nunique"), revenue=("price", "sum")
    )
    repeat = c["n"] > 1
    return float(repeat.mean()), float(
        c.loc[repeat, "revenue"].sum() / c["revenue"].sum()
    )


def seller_churn(sellers: pd.DataFrame) -> tuple[int, int, float]:
    """(sellers who started by 2017-12, how many stopped by 2018-05,
    share of all sellers active in only one month)."""
    old = sellers[sellers["first_month"] <= pd.Period("2017-12", "M")]
    stopped = old[old["last_month"] <= CHURN_CUTOFF]
    one_month = (sellers["first_month"] == sellers["last_month"]).mean()
    return len(old), len(stopped), float(one_month)


def lateness_vs_review(delivered: pd.DataFrame) -> pd.DataFrame:
    """Review score by how early/late the order arrived."""
    d = delivered.dropna(subset=["review_score", "days_late"])
    bucket = pd.cut(
        d["days_late"],
        [-999, -7, 0, 3, 7, 14, 999],
        labels=[
            "7+ early",
            "0-7 early",
            "1-3 late",
            "4-7 late",
            "8-14 late",
            "15+ late",
        ],
    )
    return d.groupby(bucket, observed=True).agg(
        orders=("order_id", "size"),
        avg_review=("review_score", "mean"),
        pct_low=("low_review", "mean"),
        revenue=("price", "sum"),
    )


def lead_funnel(t: Tables) -> tuple[pd.DataFrame, float, float]:
    """(conversion by lead origin, overall conversion,
    share of closed-deal sellers with at least one sale)."""
    m = t.leads.merge(t.deals[["mql_id", "seller_id"]], on="mql_id", how="left")
    m["closed"] = m["seller_id"].notna()
    m["origin"] = m["origin"].fillna("missing")
    by_origin = (
        m.groupby("origin")
        .agg(leads=("mql_id", "size"), conversion=("closed", "mean"))
        .sort_values("leads", ascending=False)
    )
    selling = t.deals["seller_id"].isin(t.items["seller_id"]).mean()
    return by_origin, float(m["closed"].mean()), float(selling)


def weak_categories(items: pd.DataFrame, min_revenue: float = 100_000) -> pd.DataFrame:
    """Categories with R$100k+ revenue, worst review first."""
    c = items.groupby("category").agg(
        revenue=("price", "sum"),
        review=("review_score", "mean"),
        pct_low=("low_review", "mean"),
        late=("late", "mean"),
    )
    return c[c["revenue"] >= min_revenue].sort_values("review")


def sections(ctx: Context) -> list[Section]:
    d = ctx.delivered
    rate, rev_share = repeat_purchase(d)
    n_old, n_stopped, one_month = seller_churn(ctx.sellers)
    late = d["late"]
    funnel, conv, selling = lead_funnel(ctx.t)
    lost = ctx.orders[ctx.orders["order_status"].isin(["canceled", "unavailable"])]
    return [
        Section(
            "W1",
            "Customers almost never come back",
            f"Bought 2+ times: {pct(rate)} of customers · "
            f"their share of revenue: {pct(rev_share)}",
        ),
        Section(
            "W2",
            "Sellers leave",
            f"Sellers who started by 2017-12: {n_old:,}\n"
            f"Stopped selling by {CHURN_CUTOFF} (no sales in the last 3 months): "
            f"{n_stopped:,} ({pct(n_stopped / n_old)})\n"
            f"Sellers active in only one month: {pct(one_month)}",
        ),
        Section(
            "W3",
            "Even a few days late wrecks the review",
            table(lateness_vs_review(d))
            + f"\nLate orders: {pct(late.mean())} of delivered · "
            f"{money(d.loc[late, 'price'].sum())} revenue",
        ),
        Section(
            "W4",
            "Big markets with a delivery problem (top 8 states by revenue)",
            table(ctx.states.head(8)[["orders", "revenue", "late", "review"]]),
        ),
        Section(
            "W5",
            "Northeast: high freight and late (worst 5 states by late rate)",
            table(
                ctx.states.sort_values("late", ascending=False).head(5)[
                    ["orders", "aov", "freight_share", "late", "review"]
                ]
            ),
        ),
        Section(
            "W6",
            "Seller sign-up funnel leaks",
            f"Leads → closed deals: {len(ctx.t.leads):,} → {len(ctx.t.deals):,} "
            f"({pct(conv)})\n"
            f"Closed-deal sellers with at least one sale: {pct(selling)}\n"
            + table(funnel),
        ),
        Section(
            "W7",
            "Big categories with weak reviews (R$100k+, worst first)",
            table(weak_categories(ctx.items).head(6)),
        ),
        Section(
            "W8",
            "Canceled / unavailable orders (small)",
            f"{len(lost):,} orders · {money(lost['price'].sum())} item value "
            "(most 'unavailable' orders have no items, so value is understated)",
        ),
    ]
