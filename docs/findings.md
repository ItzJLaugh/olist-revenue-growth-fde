# Findings: Where Olist Loses Revenue and Where It Wins

**Question:** Where does Olist's next revenue growth come from?
**Data window:** Jan 2017 to Aug 2018 (full months only) · **Revenue** = item price of delivered
orders · **Delivered revenue:** R$13.18M across 96,211 orders

Every number below comes from one command, and the raw output is saved in
[E3](evidence/E3-weak-points.md) and [E4](evidence/E4-strengths.md):

```bash
uv run python -m fde_agent.findings
```

Code: [`weak_points.py`](../src/fde_agent/weak_points.py) (W1–W8) and
[`strengths.py`](../src/fde_agent/strengths.py) (S1–S6). Each section of the output
(W1…W8, S1…S6) matches a row below.

---

## Summary

```
late delivery (RJ, BA, Northeast) ──► 1–2★ review ──► customer never returns (3%)
                                                          │
new sellers leave (54%) ──► fewer products ──► revenue growth flattens in 2018
```

- **Biggest leaks:** almost no repeat customers, sellers leaving within months, and late
  deliveries that wreck reviews.
- **Biggest strengths:** installments lift order value, a few categories are booming, and the
  top 10% of sellers bring in two thirds of sales.
- **Warning:** revenue grew 3.4× during 2017 but only 4% from 2018 Q1 to Q2.

---

## Weak points (revenue leaks)

| # | Weak point | Evidence | Why it matters |
|---|---|---|---|
| W1 | **Customers almost never come back** | 3.0% of customers bought twice or more. They bring in 5.5% of revenue. | Nearly all revenue depends on finding new customers every time. |
| W2 | **Sellers leave** | 54% of sellers who started by Dec 2017 made no sales in Jun–Aug 2018. 23% of all sellers sold in only one month. | Fewer sellers means fewer products. Top sellers are the ones who stay (S6). |
| W3 | **Even a few days late wrecks the review** | Avg review: 4.17 on time → 3.29 at 1–3 days late → 2.11 at 4–7 days late. At 4+ days late, 68–80% of reviews are 1–2★. 8.1% of orders are late (R$1.16M). | The drop starts the day the estimate passes. |
| W4 | **Rio de Janeiro and Bahia** | RJ is the #2 market (R$1.75M), but 14% of its orders are late vs 6% in São Paulo, and its avg review is 3.97. Bahia: also 14% late. | A large market where the cause is known. |
| W5 | **Northeast pays high freight and gets late orders** | Freight is 26–30% of what customers pay in AL, MA, PI, CE, SE (18% in SP). 15–24% of orders there are late. | Customers buy anyway (S3), so fixing this has room to pay off. |
| W6 | **Seller sign-up funnel leaks** | 8,000 leads → 842 deals (10.5%). Only 45% of signed sellers made a sale. Email leads convert at 3% and social at 6%, vs 12% for search. | Paying for sellers who never sell. |
| W7 | **Large categories with weak reviews** | office_furniture 3.52★ (25% low), bed_bath_table 3.92★ (R$1.02M), furniture_decor 3.96★, computers_accessories 3.99★. | Bulky items: likely shipping damage or delays (not tested yet). |
| W8 | Canceled / unavailable orders | 1,182 orders, about R$92k. | Small. Not a priority. |

## Strengths (working better than expected)

| # | Strength | Evidence | Why it matters |
|---|---|---|---|
| S1 | **Installments lift order value** | Avg order: R$100 at 1 installment → R$157 at 4–6 → R$301 at 7–10. The 7–10 band is 12% of orders but 26% of revenue. | A low-cost lever for raising order value. |
| S2 | **Booming categories** | Jan–Aug 2018 vs 2017: baby +269%, watches_gifts +242%, health_beauty +210%, housewares +207%. | Where to recruit sellers first. |
| S3 | **Remote states spend more per order** | Avg order 25–59% above the overall average in PB, AL, PA, PI, RN, MT. | Demand is there despite freight and delays (W5). |
| S4 | **Most orders arrive early** | 79% arrive 7+ days before the estimate, and those average 4.31★. | Estimates are padded, which protects reviews. |
| S5 | **Fast 2017 growth** | Quarterly revenue went R$0.71M → R$2.36M during 2017. 2018 is flat (R$2.70M → R$2.81M). 2018 Q3 has only July and August. | Growth needs a new driver. |
| S6 | **Top sellers stay, diversify, and price higher** | The top 10% (294 sellers) bring in 67% of sales. Share of sellers who are top 10%, by months active: 1% (0–3 months) → 30% (12–18) → 43% (18+). By number of categories: 4% (1 category) → 41% (6+). By avg price: 2% (under R$50) → 26% (over R$500). | Keeping sellers past 12 months is the clearest threshold. |

---

## Where to dig next (proposed, not yet tested)

These are hypotheses, not results. Each one will go through the loop in
[notes.md](notes.md#6-hypothesis-log): test → size in R$ → kill criteria → solutions → pilot.

1. **Fix late deliveries in RJ and BA** (W3, W4). Proposed pilot: pad the delivery estimate,
   or warn customers before the date passes, in one state. Success metric: share of 1–2★
   reviews.
2. **Keep sellers past month 12** (W2, S6). First question: what do sellers who leave do
   differently in their first 3 months?
3. **Promote installments on items over R$200** (S1). First question: does offering more
   installments cause bigger orders, or do expensive items just need them? This is
   correlation only so far.

## Caveats

- **Correlation, not cause.** None of these tables prove that one thing causes another.
- **No commission data.** Seller sales stand in for what Olist earns.
- **Review and lateness bands for sellers** are skewed by tiny sellers (5 orders, easy perfect
  scores). Among sellers with 30+ orders, reviews and lateness don't separate top sellers.
- **Funnel timing.** Some closed-deal sellers signed close to the end of the data, so 45%
  selling understates the long-run rate.
- **Data license:** CC BY-NC-SA 4.0, © Olist. Non-commercial use only.
