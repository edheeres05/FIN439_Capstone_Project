"""Interpret the financing evidence in Oracle's filing before routing its downside review."""
import hashlib
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PACK = json.loads((ROOT / "sources/filing.json").read_text(encoding="utf-8"))
ENDPOINT = "https://genai.rcac.purdue.edu/api/chat/completions"
SYSTEM = """You are reviewing Oracle's filing for an educational paper-portfolio committee.
Answer the question using only the supplied analyst-prepared source cards. Distinguish revenue recognition from cash collections, elapsed periods from future periods, and funding sources from uses.
Return one JSON object with exactly these keys: finding, citations, reasoning.
finding must be coverage_established, coverage_not_established, or insufficient_evidence.
citations must be a list of objects with id and quote, where quote is an exact supporting excerpt of at least four words from the indicated card.
Explain why the evidence does or does not resolve the claim. Cite the cash actually received and the spending evidence. No price prediction, allocation instructions or extra fields."""


def messages():
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": json.dumps(PACK, indent=2, ensure_ascii=False)}]


def prompt_digest():
    return hashlib.sha256(json.dumps(messages(), ensure_ascii=False).encode()).hexdigest()


def request_filing_review():
    """Call Purdue GenAI Studio. The authenticated account supplies the actual model ID."""
    key = os.environ.get("GENAI_API_KEY", "").strip()
    model = os.environ.get("GENAI_MODEL", "").strip()
    if not key or not model:
        raise ValueError("Set GENAI_API_KEY and GENAI_MODEL locally to use Purdue GenAI Studio.")
    body = {"model": model, "messages": messages(), "stream": False, "temperature": 0}
    request = urllib.request.Request(ENDPOINT, data=json.dumps(body).encode(),
                                     headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=45) as response:
            payload = json.load(response)
        raw = payload["choices"][0]["message"]["content"]
        if not isinstance(raw, str) or not raw.strip():
            raise ValueError("No review text returned.")
        return {"model": payload.get("model") or model, "raw": raw, "requested_model": model}
    except urllib.error.HTTPError as exc:
        raise ValueError(f"Purdue returned HTTP {exc.code}. Record the status for the manual protocol.") from None
    except (urllib.error.URLError, TimeoutError, ValueError, IndexError, KeyError, TypeError) as exc:
        raise ValueError("Purdue request failed. Record the failure and use the manual protocol. "
                         + type(exc).__name__) from None


def validate_response(raw):
    parsed = json.loads(raw)
    fields = {"finding", "citations", "reasoning"}
    if not isinstance(parsed, dict) or set(parsed) != fields:
        raise ValueError("Review must contain exactly finding, citations and reasoning.")
    if parsed["finding"] not in ("coverage_established", "coverage_not_established", "insufficient_evidence"):
        raise ValueError("Unknown financing finding.")
    if not isinstance(parsed["reasoning"], str) or len(parsed["reasoning"].strip()) < 30:
        raise ValueError("The finding requires a reason tied to the financing question.")
    citations = parsed["citations"]
    if not isinstance(citations, list) or not 2 <= len(citations) <= len(PACK["cards"]):
        raise ValueError("Provide two or more distinct source citations.")
    references = set()
    for item in citations:
        if not isinstance(item, dict) or set(item) != {"id", "quote"}:
            raise ValueError("Malformed citation.")
        key, quote = item["id"], item["quote"]
        if not isinstance(key, str) or key not in PACK["cards"] or key in references:
            raise ValueError("Unknown or duplicate evidence card.")
        if not isinstance(quote, str) or len(quote.split()) < 4 or quote not in PACK["cards"][key]:
            raise ValueError("Citation does not match the source card.")
        references.add(key)
    if not {"PREPAY", "CAPEX"}.issubset(references):
        raise ValueError("The financing claim requires both receipts and spending evidence.")
    # No card quantifies full remaining FY27 spend AND already-collected unrestricted funds for it.
    if parsed["finding"] == "coverage_established":
        raise ValueError("This filing packet cannot substantiate full pre-funding. Escalate the claim.")
    return parsed


def make_receipt(raw, model, route, reviewer_note, failure=""):
    if route not in ("Purdue API", "Manual after API failure") or not isinstance(model, str) or not model.strip():
        raise ValueError("Identify the route and the model shown by Purdue.")
    if route == "Manual after API failure" and (not isinstance(failure, str) or not failure.strip()):
        raise ValueError("Describe the actual API failure.")
    if not isinstance(reviewer_note, str) or not reviewer_note.strip():
        raise ValueError("Record your independent check and disposition.")
    parsed = validate_response(raw)
    return {"reviewed_at": datetime.now(timezone.utc).isoformat(), "route": route, "model": model,
            "api_failure": failure, "prompt_sha256": prompt_digest(), "messages": messages(),
            "raw": raw, "parsed": parsed, "independent_check": reviewer_note.strip()}


def review_status(receipt):
    if receipt is None:
        return "awaiting_filing_review"
    if not isinstance(receipt, dict):
        raise ValueError("Expected a saved filing-review object.")
    if receipt.get("messages") != messages() or receipt.get("prompt_sha256") != prompt_digest():
        raise ValueError("The review refers to a different source packet or prompt.")
    verified = make_receipt(receipt["raw"], receipt["model"], receipt["route"],
                            receipt["independent_check"], receipt.get("api_failure", ""))
    if verified["parsed"] != receipt.get("parsed"):
        raise ValueError("Saved finding does not match the original model response.")
    return verified["parsed"]["finding"]
