"""Deterministic maths: every number in the brief comes from here, not from the LLM."""
from collections import Counter
from datetime import datetime, timezone
from statistics import median, quantiles
import requests

CURRENCY = {"in": "INR", "us": "USD", "gb": "GBP", "ca": "CAD", "au": "AUD", "de": "EUR", "fr": "EUR",
            "nl": "EUR", "it": "EUR", "es": "EUR", "at": "EUR", "be": "EUR", "sg": "SGD", "za": "ZAR",
            "nz": "NZD", "br": "BRL", "pl": "PLN", "ch": "CHF", "mx": "MXN"}
ALIASES = {"postgres": "postgresql", "js": "javascript", "node": "node.js", "nodejs": "node.js",
           "reactjs": "react", "react.js": "react", "k8s": "kubernetes", "powerbi": "power bi",
           "ms excel": "excel", "microsoft excel": "excel", "amazon web services": "aws",
           "ml": "machine learning", "golang": "go"}
# Below the first bound = hourly; below the second = monthly. Heuristic, stated in the brief.
BOUNDS = {"INR": (3000, 100000), "ZAR": (1500, 80000), "MXN": (1000, 80000)}


def annualise(value: float, currency: str) -> float:
    hourly, monthly = BOUNDS.get(currency, (500, 20000))
    return value * 2080 if value < hourly else value * 12 if value < monthly else value


def confidence(n: int) -> str:
    return "High" if n >= 30 else "Medium" if n >= 10 else "Low"


def fx_rate(src: str, dst: str):
    if src == dst:
        return 1.0
    try:
        r = requests.get("https://api.frankfurter.app/latest", params={"from": src, "to": dst}, timeout=10)
        return r.json()["rates"][dst]
    except Exception:
        return None


def compensation(postings, country, wanted):
    local = CURRENCY[country]
    target = (wanted or local).upper()
    rate, note = fx_rate(local, target), None
    if rate is None:
        rate, target, note = 1.0, local, f"Currency conversion unavailable; showing {local}."
    pay = []
    for p in postings:
        values = [v for v in (p["salary_min"], p["salary_max"]) if v and v > 0]
        if values and not p["predicted"]:  # Adzuna estimates are not employer disclosures
            pay.append(sum(annualise(v, local) for v in values) / len(values) * rate)
    q = quantiles(pay, n=4, method="inclusive") if len(pay) >= 3 else None
    return {"currency": target, "period": "year", "disclosed": len(pay),
            "disclosed_share_pct": round(100 * len(pay) / len(postings)) if postings else 0,
            "median": round(median(pay)) if pay else None,
            "p25": round(q[0]) if q else None, "p75": round(q[2]) if q else None,
            "note": note}


def demand(postings, total):
    ages = []
    for p in postings:
        try:
            made = datetime.fromisoformat(p["created"].replace("Z", "+00:00"))
            ages.append((datetime.now(timezone.utc) - made).days)
        except (ValueError, TypeError):
            pass
    return {"postings_analysed": len(postings), "api_total_matches": total,
            "posted_last_7_days": sum(a <= 7 for a in ages),
            "median_age_days": round(median(ages)) if ages else None,
            "top_employers": Counter(p["company"] for p in postings if p["company"] != "Unknown").most_common(5)}


def top_skills(facts, n_postings):
    count = Counter()
    for f in facts:
        names = {" ".join(s.lower().split()) for s in f["skills"]}
        count.update({ALIASES.get(s, s) for s in names})  # once per posting
    return [{"skill": s, "postings": c, "share_pct": round(100 * c / n_postings)}
            for s, c in count.most_common(10)]
