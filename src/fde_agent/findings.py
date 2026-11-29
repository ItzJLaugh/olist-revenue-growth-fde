"""Revenue findings: prints the weak points (W1-W8), then the strengths (S1-S6).

Run from the repo root:  uv run python -m fde_agent.findings
"""

import pandas as pd

from fde_agent import strengths, weak_points
from fde_agent.context import END, START, Context, Section, build_context, load_all


def render(s: Section) -> str:
    heading = f"{s.id}. {s.title}"
    return f"\n{heading}\n{'-' * len(heading)}\n{s.body}"


def report(ctx: Context) -> str:
    d = ctx.delivered
    bar = "=" * 40
    out = [
        f"Window {START}..{END} · delivered revenue R${d['price'].sum():,.0f}"
        f" · {len(d):,} delivered orders",
        f"\n{bar}\nWEAK POINTS (revenue leaks)\n{bar}",
        *map(render, weak_points.sections(ctx)),
        f"\n{bar}\nSTRENGTHS (working better than expected)\n{bar}",
        *map(render, strengths.sections(ctx)),
    ]
    return "\n".join(out)


if __name__ == "__main__":
    pd.set_option("display.width", 120)
    print(report(build_context(load_all())))
