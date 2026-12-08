"""Student-operated offline runner. Run from a clean checkout at the pushed prediction commit."""
import argparse
from datetime import datetime, timezone
import json
import math
import re
import subprocess

from capstone import BASE_INPUTS, ROOT, analyse, saved_receipt
from filing_review import review_status

UNITS = {"growth_shift_pp": "percentage points", "gross_margin_shift_pp": "percentage points",
         "fy28_capex_pct": "percent of baseline FY2028 capex"}
BOUNDS = {"growth_shift_pp": (-2, 2), "gross_margin_shift_pp": (-1, 1), "fy28_capex_pct": (-10, 10)}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("prediction_commit", help="Full 40-character SHA of the already-pushed prediction")
    sha = parser.parse_args().prediction_commit
    if not re.fullmatch("[0-9a-f]{40}", sha) or git("rev-parse", "HEAD") != sha:
        raise ValueError("Check out the full prediction commit before running.")
    if git("diff", "HEAD", "--name-only", "--", "."):
        raise ValueError("Tracked project files differ from the prediction commit.")
    prefix = git("rev-parse", "--show-prefix")
    name = "docs/locked-prediction.json"
    prediction = json.loads(git("show", f"{sha}:{prefix}{name}"))
    driver = prediction["input"]
    if driver not in BASE_INPUTS or prediction["units"] != UNITS[driver]:
        raise ValueError("Use a supported driver and its declared unit.")
    old, new = prediction["old"], prediction["new"]
    lo, hi = BOUNDS[driver]
    if type(old) not in (int,float) or type(new) not in (int,float) or not math.isfinite(new):
        raise ValueError("Old and new must be finite numbers.")
    if old != BASE_INPUTS[driver] or old == new or not lo <= new <= hi:
        raise ValueError("Incorrect baseline or inadmissible changed value.")
    for key in ("fixed","expected_corporate","expected_portfolio","expected_action","expected_system","reason"):
        if not isinstance(prediction[key], str) or not prediction[key].strip():
            raise ValueError("Missing prediction field: " + key)
    stamp = datetime.fromisoformat(prediction["written_at"])
    now = datetime.now(timezone.utc)
    if stamp.utcoffset() is None or stamp > now:
        raise ValueError("A prior prediction timestamp with timezone is required.")
    committed = json.loads(git("show", f"{sha}:{prefix}outputs/filing-review.json"))
    receipt = saved_receipt()
    if receipt != committed or review_status(receipt) == "awaiting_filing_review":
        raise ValueError("Use the same committed filing review in both runs.")
    output = ROOT / "outputs" / "locked-result.json"
    if output.exists():
        raise FileExistsError("A result is already preserved. Use a fresh clean checkout to replicate it.")
    record = {"prediction_commit": sha, "prediction": prediction, "run_at_utc": now.isoformat(),
              "review_prompt_sha256": receipt["prompt_sha256"],
              "before": analyse(receipt=receipt), "after": analyse({**BASE_INPUTS, driver:new}, receipt=receipt)}
    encoded = json.dumps(record, indent=2, allow_nan=False) + "\n"
    with output.open("x", encoding="utf-8") as handle:
        handle.write(encoded)
    print(output)


if __name__ == "__main__":
    main()
