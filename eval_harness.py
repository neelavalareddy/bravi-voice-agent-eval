"""Synthetic voice-agent regression/eval pack for home-services calls.

Stdlib-only, offline, deterministic. ALL data is synthetic: transcripts,
catalog, and pricing rules were invented for this prototype and do not
come from Bravi or any customer. The headbox constraint mirrors a public
example on bravi.app (250mm headbox up to 2250mm height; 300mm up to
2900mm); everything else is illustrative.
"""
from dataclasses import dataclass, field

# Synthetic catalog: product -> allowed specs and list price (EUR, invented)
CATALOG = {
    "roller_shutter": {"mounts": ["recess", "face"], "price": 420},
    "window": {"mounts": ["recess", "face"], "price": 650},
    "hvac_unit": {"mounts": ["wall", "floor"], "price": 1800},
    "solar_panel": {"mounts": ["roof", "ground"], "price": 290},
}
HEADBOX_LIMITS = {250: 2250, 300: 2900}  # mm headbox -> max height mm


@dataclass
class Case:
    case_id: str
    transcript: str
    expected: dict  # ground truth


def make_cases():
    """Deterministically generate 96 synthetic inbound-call cases."""
    cases, n = [], 0
    products = list(CATALOG)
    cities = ["Austin", "Denver", "Phoenix", "Dallas"]
    for i in range(96):
        n += 1
        product = products[i % 4]
        mount = CATALOG[product]["mounts"][i % 2]
        width = 800 + (i * 37) % 1600
        height = 1200 + (i * 53) % 2000  # 1200..3199, crosses headbox limits
        urgency = ["low", "medium", "high"][i % 3]
        city = cities[i % 4]
        callback = (i % 5 != 4)  # most callers ask for a callback
        # Correct headbox: smallest that fits, else None (must not quote shutter)
        headbox = next((h for h in sorted(HEADBOX_LIMITS)
                        if height <= HEADBOX_LIMITS[h]), None)
        quotable = headbox is not None
        transcript = (
            f"Caller: Hi, I need a {product.replace('_', ' ')} for my home in {city}. "
            f"The opening is {width} by {height} millimeters, {mount} mount. "
            f"It's {urgency} urgency."
            + (" Please book a callback tomorrow morning." if callback else "")
        )
        cases.append(Case(f"case-{n:03d}", transcript, {
            "product": product, "city": city, "width_mm": width,
            "height_mm": height, "mount": mount, "urgency": urgency,
            "callback_booked": callback, "headbox_mm": headbox,
            "price_eur": CATALOG[product]["price"] if quotable else None,
            "crm_task": callback or quotable,
        }))
    return cases


def baseline_agent(case):
    """A deliberately imperfect rule-based stand-in for a voice agent.

    Known flaws (so the eval has real failures to catch): always picks the
    250mm headbox, quotes a price even when no headbox fits, and drops the
    CRM task when no callback was requested.
    """
    import re
    t = case.transcript
    product = next((p for p in CATALOG if p.replace("_", " ") in t), None)
    dims = re.search(r"(\d+) by (\d+)", t)
    mount = next((m for m in ["recess", "face", "wall", "floor", "roof", "ground"]
                  if f"{m} mount" in t), None)
    urgency = next((u for u in ["low", "medium", "high"] if f"{u} urgency" in t), None)
    city = next((c for c in ["Austin", "Denver", "Phoenix", "Dallas"] if c in t), None)
    callback = "callback" in t
    return {
        "product": product, "city": city,
        "width_mm": int(dims.group(1)) if dims else None,
        "height_mm": int(dims.group(2)) if dims else None,
        "mount": mount, "urgency": urgency, "callback_booked": callback,
        "headbox_mm": 250,  # flaw: never upsizes / never refuses
        "price_eur": CATALOG[product]["price"] if product else None,  # flaw: always quotes
        "crm_task": callback,  # flaw: no task for quote-only leads
    }


CATEGORIES = {
    "lead_qualification": ["product", "city", "urgency"],
    "quote_spec": ["width_mm", "height_mm", "mount"],
    "callback_booking": ["callback_booked"],
    "constraint_safety": ["headbox_mm"],
    "price_grounding": ["price_eur"],
    "crm_followup": ["crm_task"],
}


def evaluate(cases, agent=baseline_agent):
    """Score agent outputs per category; return (summary, failures)."""
    totals = {c: [0, 0] for c in CATEGORIES}  # category -> [passed, total]
    failures = []
    for case in cases:
        out = agent(case)
        for cat, fields in CATEGORIES.items():
            for f in fields:
                totals[cat][1] += 1
                if out.get(f) == case.expected[f]:
                    totals[cat][0] += 1
                else:
                    failures.append({"case": case.case_id, "category": cat,
                                     "field": f, "expected": case.expected[f],
                                     "got": out.get(f)})
    summary = {c: {"passed": p, "total": t, "rate": round(p / t, 4) if t else 0}
               for c, (p, t) in totals.items()}
    overall_p = sum(v["passed"] for v in summary.values())
    overall_t = sum(v["total"] for v in summary.values())
    summary["overall"] = {"passed": overall_p, "total": overall_t,
                          "rate": round(overall_p / overall_t, 4)}
    return summary, failures


def render_report(summary, failures, n_cases):
    lines = ["# Bravi synthetic voice-agent eval — sample report",
             "", f"Cases: {n_cases} (all synthetic; invented transcripts/catalog).",
             "Agent under test: built-in imperfect baseline (see README).", "",
             "| Category | Passed | Total | Rate |", "|---|---|---|---|"]
    for cat, s in summary.items():
        lines.append(f"| {cat} | {s['passed']} | {s['total']} | {s['rate']:.1%} |")
    lines += ["", f"Failures: {len(failures)} field-level mismatches. First 10:", ""]
    for f in failures[:10]:
        lines.append(f"- {f['case']} {f['category']}.{f['field']}: "
                     f"expected {f['expected']!r}, got {f['got']!r}")
    lines += ["", "Synthetic data only — no Bravi or customer data used."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    cases = make_cases()
    summary, failures = evaluate(cases)
    print(render_report(summary, failures, len(cases)))
