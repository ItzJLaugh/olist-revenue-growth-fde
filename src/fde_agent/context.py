"""Shared building blocks for the findings: tables, the analysis window, formatting.

Window: full months only, 2017-01 to 2018-08 (the data thins out before and after).
Revenue here = item price of delivered orders (freight goes to carriers, not Olist).
"""

from dataclasses import dataclass

import pandas as pd

from fde_agent.data import DATA_DIR, load_table

START = pd.Period("2017-01", "M")
END = pd.Period("2018-08", "M")
TOP_SHARE = 0.10  # "top sellers" = top 10% by sales
MIN_ORDERS = 300  # ignore states with fewer orders (too noisy)


@dataclass(frozen=True)
class Tables:
    orders: pd.DataFrame
    items: pd.DataFrame
    reviews: pd.DataFrame
    products: pd.DataFrame
    customers: pd.DataFrame
    payments: pd.DataFrame
    leads: pd.DataFrame
    deals: pd.DataFrame
    categories: pd.DataFrame


@dataclass(frozen=True)
class Context:
    """Everything a finding needs, built once."""

    t: Tables
    orders: pd.DataFrame  # every order in the window
    delivered: pd.DataFrame  # delivered orders only
    items: pd.DataFrame  # items of delivered orders
    sellers: pd.DataFrame  # one row per seller, ranked by sales
    states: pd.DataFrame  # one row per customer state


@dataclass(frozen=True)
class Section:
    """One finding: id (W1, S1, …), title, and its exact printed output."""

    id: str
    title: str
    body: str


def load_all() -> Tables:
    return Tables(
        orders=load_table("orders"),
        items=load_table("order_items"),
        reviews=load_table("order_reviews"),
        products=load_table("products"),
        customers=load_table("customers"),
        payments=load_table("order_payments"),
        leads=load_table("marketing_qualified_leads"),
        deals=load_table("closed_deals"),
        categories=pd.read_csv(
            DATA_DIR / "product_category_name_translation.csv",
            encoding="utf-8-sig",  # file starts with a byte-order mark
        ),
    )


def order_table(t: Tables) -> pd.DataFrame:
    """One row per order in the window, with value, review, lateness and state."""
    o = t.orders.copy()
    purchased = pd.to_datetime(o["order_purchase_timestamp"])
    delivered_at = pd.to_datetime(o["order_delivered_customer_date"])
    estimated = pd.to_datetime(o["order_estimated_delivery_date"])
    o["purchased"] = purchased
    o["month"] = purchased.dt.to_period("M")
    o["quarter"] = purchased.dt.to_period("Q").astype(str)
    o["year"] = purchased.dt.year
    o["month_of_year"] = purchased.dt.month
    o["late"] = delivered_at > estimated
    o["days_late"] = (delivered_at - estimated).dt.days
    o["delivered"] = o["order_status"] == "delivered"
    o = o[(o["month"] >= START) & (o["month"] <= END)]

    value = t.items.groupby("order_id").agg(
        price=("price", "sum"), freight=("freight_value", "sum")
    )
    review = t.reviews.groupby("order_id")["review_score"].mean()
    o = o.merge(value, on="order_id", how="left").merge(
        review, on="order_id", how="left"
    )
    o = o.merge(
        t.customers[["customer_id", "customer_unique_id", "customer_state"]],
        on="customer_id",
    )
    # 1.0 = 1-2 star review, 0.0 = 3-5 star, NaN = no review (skipped by mean)
    o["low_review"] = (
        (o["review_score"] <= 2).astype(float).where(o["review_score"].notna())
    )
    o["freight_share"] = o["freight"] / (o["price"] + o["freight"])
    return o


def item_table(t: Tables, orders: pd.DataFrame) -> pd.DataFrame:
    """One row per item of a delivered order, with its order's month, review, lateness
    and its product category in English."""
    delivered = orders[orders["delivered"]]
    cols = [
        "order_id",
        "purchased",
        "month",
        "year",
        "month_of_year",
        "review_score",
        "low_review",
        "late",
    ]
    return (
        t.items.merge(delivered[cols], on="order_id")
        .merge(t.products[["product_id", "product_category_name"]], on="product_id")
        .merge(t.categories, on="product_category_name", how="left")
        .rename(columns={"product_category_name_english": "category"})
    )


def seller_table(items: pd.DataFrame) -> pd.DataFrame:
    """One row per seller, ranked by sales. is_top = in the top 10% by sales."""
    s = items.groupby("seller_id").agg(
        sales=("price", "sum"),
        orders=("order_id", "nunique"),
        avg_price=("price", "mean"),
        categories=("category", "nunique"),
        first_month=("month", "min"),
        last_month=("month", "max"),
        first_sale=("purchased", "min"),
        last_sale=("purchased", "max"),
    )
    s["months_active"] = (s["last_sale"] - s["first_sale"]).dt.days / 30
    s = s.sort_values("sales", ascending=False)
    n_top = round(len(s) * TOP_SHARE)
    s["is_top"] = [i < n_top for i in range(len(s))]
    return s


def state_table(delivered: pd.DataFrame) -> pd.DataFrame:
    """Customer states with MIN_ORDERS+ orders, largest revenue first."""
    s = delivered.groupby("customer_state").agg(
        orders=("order_id", "size"),
        revenue=("price", "sum"),
        aov=("price", "mean"),
        freight_share=("freight_share", "mean"),
        late=("late", "mean"),
        review=("review_score", "mean"),
    )
    s["aov_vs_avg"] = s["aov"] / delivered["price"].mean() - 1
    s = s[s["orders"] >= MIN_ORDERS]
    return s.sort_values("revenue", ascending=False)


def build_context(t: Tables) -> Context:
    orders = order_table(t)
    delivered = orders[orders["delivered"]]
    items = item_table(t, orders)
    return Context(
        t=t,
        orders=orders,
        delivered=delivered,
        items=items,
        sellers=seller_table(items),
        states=state_table(delivered),
    )


def pct(x: float) -> str:
    return f"{x:.1%}"


def money(x: float) -> str:
    return f"R${x:,.0f}"


def table(df: pd.DataFrame | pd.Series) -> str:
    return df.round(2).to_string()
