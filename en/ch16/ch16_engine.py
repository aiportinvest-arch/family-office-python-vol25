"""Chapter 16 (b): call the engine's US queries, check them against (a), and
reconcile the two example cards on the screen."""

import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("Without the site source, read the output under out/")
    sys.exit(2)
sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(root) / "engine"), str(Path(__file__).parent)]
from aifi_core import api  # noqa: E402
from ch16_formula import estate_tax, gift_credit_used, home_exclusion  # noqa: E402


def ask(kind, spec):
    return api.kr.query(kind, spec).value


def same(label, engine, mine):
    assert abs(engine - mine) < 1, (label, engine, mine)
    print(f"match  {label}: ${engine:,.0f}")


base = {
    "year": 2026,
    "decedent_status": "us_citizen_or_domiciliary",
    "gross_estate_usd": 4_000_000,
    "deductions_other_usd": 0,
    "adjusted_taxable_gifts_usd": 0,
}
nra = dict(base, decedent_status="nonresident_alien", gross_estate_usd=400_000)
same(
    "tax on a citizen's $4,000,000 estate",
    ask("us_estate_tax_federal", base)["estate_tax_usd"],
    estate_tax(4_000_000),
)
same(
    "tax on a nonresident's $400,000",
    ask("us_estate_tax_federal", nra)["estate_tax_usd"],
    estate_tax(400_000, nonresident=True),
)
gift = {
    "year": 2026,
    "donor_status": "us_citizen_or_resident",
    "prior_taxable_gifts_usd": 0,
    "gifts": [
        {
            "donee": "kid",
            "donee_kind": "other",
            "value_usd": 100_000,
            "present_interest": True,
        }
    ],
}
for prior in (0, 31_000):
    r = ask(
        "us_gift_tax_federal",
        dict(gift, prior_taxable_gifts_usd=prior, prior_gift_tax_paid_usd=0),
    )
    same(
        f"credit left (earlier taxable {prior:,})",
        r["unified_credit_remaining_after_usd"],
        gift_credit_used(100_000, prior)[2],
    )
sale = {
    "gain_usd": 380_000,
    "filing_status": "mfj",
    "owned_months_in_5y": 60,
    "used_as_residence_months_in_5y": 60,
    "prior_exclusion_within_2y": False,
    "spouse_used_as_residence_months_in_5y": 60,
    "spouse_prior_exclusion_within_2y": False,
}
same(
    "§121 excluded amount",
    ask("us_sec121_exclusion", sale)["excluded_usd"],
    home_exclusion(380_000),
)
rows = [
    {
        "year": y,
        "donee": "child",
        "donee_kind": "other",
        "value_usd": v,
        "present_interest": True,
    }
    for y, v in ((2025, 50_000), (2026, 100_000))
]
h = ask(
    "us_gift_history_table",
    {"donor_status": "us_citizen_or_resident", "gifts_history_us": rows},
)
print(
    f"\nHistory table: basic exclusion used "
    f"${h['lifetime_basic_exclusion_used_usd']:,.0f} · "
    f"credit left ${h['lifetime_credit_remaining_usd']:,.0f}"
)
for label, kind, spec in (
    ("death in 2027", "us_estate_tax_federal", dict(base, year=2027)),
    (
        "status left blank",
        "us_estate_tax_federal",
        dict(base, decedent_status=None),
    ),
    (
        "gift in 2023",
        "us_gift_history_table",
        {
            "donor_status": "us_citizen_or_resident",
            "gifts_history_us": [dict(rows[0], year=2023)],
        },
    ),
):
    u = ask(kind, spec)
    print(f"{label}: {u.code}")
