"""Join the cash-flow scenario, ETF targets, and the two sector monitors."""
import json
import math
import sys
from datetime import date
from pathlib import Path

from filing_review import review_status
from investment import engine

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "corporate"))
from orcl_project1_application import run_case

REVIEW_DATE = "2026-12-07"
BASE_INPUTS = {"growth_shift_pp": -1.0, "gross_margin_shift_pp": -0.5, "fy28_capex_pct": 0.0}
RECEIPT = ROOT / "outputs/filing-review.json"


def source_file(name):
    return json.loads((ROOT / "sources" / name).read_text(encoding="utf-8"))


def issuer_weight(card, decision_date):
    if (card["fund"], card["series"], card["share_class"], card["issuer"], card["isin"],
        card["instrument"], card["currency_unit"]) != (
        "VOO", "S000002839", "C000092055", "ORCL", "US68389X1054", "common equity", "USD thousands"):
        raise ValueError("The holding does not match the declared fund, issuer, instrument or units.")
    observed, filed, decision = map(date.fromisoformat, [card["as_of"], card["filed"], decision_date])
    if not observed <= filed <= decision:
        raise ValueError("The holding was not available on the decision date.")
    holding, nav = card["position"], card["net_assets"]
    if not 0 < holding < nav or not math.isfinite(nav):
        raise ValueError("Invalid position or fund net assets.")
    weight = holding / nav
    reported = card["form_reported_percent"]
    if not math.isfinite(reported) or abs(100 * weight - reported) > 0.001:
        raise ValueError("Holding does not reconcile to the Form N-PORT percentage within 0.001 pp.")
    return weight


def sector_warning(card, decision_date):
    if card["unit"] != "monthly total return percent, rounded to 0.1 percentage point":
        raise ValueError("Wrong sector return units.")
    captured = date.fromisoformat(card["captured"])
    if captured > date.fromisoformat(decision_date):
        raise ValueError("The sector snapshot was not available on the decision date.")
    if card["months"] != ["2026-10-31", "2026-11-30"] or set(card["returns"]) != {"XLK", "RSPT"}:
        raise ValueError("Expected the two named sector proxies and completed months.")
    if date.fromisoformat(card["months"][-1]) > captured:
        raise ValueError("Sector returns were captured before the final month closed.")
    values = [v for pair in card["returns"].values() for v in pair]
    if any(len(pair) != 2 for pair in card["returns"].values()) or not all(
            isinstance(v, (int, float)) and math.isfinite(v) and v >= -100 for v in values):
        raise ValueError("Missing or invalid sector observations.")
    return all(v < 0 for v in values)


def analyse(inputs=None, *, holding=None, sector=None, receipt=None, decision_date=REVIEW_DATE):
    drivers = dict(BASE_INPUTS) if inputs is None else dict(inputs)
    if drivers.keys() != BASE_INPUTS.keys():
        raise ValueError("Expected the three declared operating-case drivers.")
    book = engine.review(decision_date=decision_date)
    base = run_case()
    downside = run_case(**drivers)
    card = source_file("voo.json") if holding is None else holding
    monitor = source_file("sector.json") if sector is None else sector
    issues = list(book["stop_reasons"])
    result = {"decision_date": decision_date, "live_allocation": 0, "case_inputs": drivers,
              "base_value_usd": base.get("indicative_per_share"),
              "case_value_usd": downside.get("indicative_per_share"),
              "base_terminal_ev_pct": base.get("terminal_share_pct"),
              "funding_failure": downside.get("failure"), "scenario_return": None,
              "portfolio_grid_feasible": book["feasible_grid_count"], "book_status": book["recommendation"],
              "holding_as_of": card.get("as_of"), "holding_filed": card.get("filed"),
              "sector_months": monitor.get("months"), "sector_returns_pct": monitor.get("returns"),
              "sector_review": None, "filing_finding": "unavailable", "rows": [], "issues": issues}
    try:
        warning = sector_warning(monitor, decision_date)
        result["sector_review"] = warning
    except (ValueError, TypeError, KeyError) as exc:
        issues.append(str(exc))
    try:
        weight = issuer_weight(card, decision_date)
        result["oracle_in_voo"] = weight
        if base["status"] == "INVALID" or downside["status"] == "INVALID":
            raise ValueError("Corporate financing/valuation failed. No issuer stress amount is supportable.")
        if base["indicative_per_share"] <= 0 or downside["indicative_per_share"] <= 0:
            raise ValueError("Cannot scale stress to a nonpositive equity value.")
        shock = downside["indicative_per_share"] / base["indicative_per_share"] - 1
        result["scenario_return"] = shock
        for row in book["rows"]:
            if row["portfolio"] not in ("Benchmark", *engine.OPTIMIZERS):
                continue
            exposure = row["weights"]["VOO"] * weight
            result["rows"].append({"name": row["portfolio"], "weights": row["weights"],
                "project2_verdict": row["verdict"], "est_net": row["net_estimate"],
                "volatility": row["volatility"], "turnover": row["one_way_turnover"],
                "oracle_through_voo": exposure, "impact_bps": exposure * shock * 10000,
                "impact_usd_per_10000": 10000 * exposure * shock})
    except (KeyError, TypeError, ValueError) as exc:
        issues.append(str(exc))
    try:
        result["filing_finding"] = review_status(receipt)
    except (ValueError, TypeError, KeyError) as exc:
        issues.append("Filing review rejected: " + str(exc))
    if issues:
        result["action"] = "Hold any new integrated paper decision; reconcile the failed input or mandate."
    elif result["sector_review"]:
        result["action"] = "Continue tracking existing paper positions. Review broad technology weakness before adding technology risk."
    else:
        result["action"] = "Continue both ETF paper portfolios under the existing mandate. Monitor Oracle separately."
    finding = result["filing_finding"]
    if issues or finding in ("awaiting_filing_review", "unavailable", "insufficient_evidence"):
        result["system_use"] = "DEFER committee use of the integrated report."
    else:
        result["system_use"] = "DEFER final adoption pending independent reproduction. The filing check clears the issuer note for supervised discussion."
    result["issuer_action"] = ("Release the downside case for supervised issuer review; the filing does not establish full pre-funding."
                               if finding == "coverage_not_established" else
                               "Hold the issuer conclusion for filing review.")
    return result


def saved_receipt():
    return json.loads(RECEIPT.read_text(encoding="utf-8")) if RECEIPT.exists() else None


if __name__ == "__main__":
    print(json.dumps(analyse(receipt=saved_receipt()), indent=2, allow_nan=False))
