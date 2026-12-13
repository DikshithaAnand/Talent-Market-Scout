"""Adzuna client, exposed as a LangChain tool."""
import os
import re
import time
import requests
from langchain_core.tools import tool


def _get(url: str, params: dict, attempts: int = 4) -> dict:
    error = "unknown error"
    for i in range(attempts):
        try:
            r = requests.get(url, params=params, timeout=20)
            if r.status_code == 200:
                return r.json()
            error = f"HTTP {r.status_code}"
            if r.status_code != 429 and r.status_code < 500:
                break  # bad key or bad request: retrying will not help
        except (requests.RequestException, ValueError) as e:
            error = type(e).__name__  # never echo the URL: it contains the key
        if i < attempts - 1:
            time.sleep(2 ** (i + 1))
    raise RuntimeError(f"Jobs API failed: {error}")


def dedupe(postings: list[dict]) -> list[dict]:
    seen, out = set(), []
    for p in postings:
        key = tuple(re.sub(r"\W+", "", p[k].lower()) for k in ("title", "company", "location"))
        if key not in seen:
            seen.add(key)
            out.append(p)
    return out


@tool(response_format="content_and_artifact")
def search_jobs(title: str, country: str, where: str = "", max_days_old: int = 30,
                limit: int = 60, title_only: bool = True):
    """Search live job postings. country is a 2-letter Adzuna code; where is a city or region."""
    found, total, error = [], 0, None
    for page in range(1, (limit + 49) // 50 + 1):
        params = {"app_id": os.environ["ADZUNA_APP_ID"], "app_key": os.environ["ADZUNA_APP_KEY"],
                  "results_per_page": 50, "max_days_old": max_days_old,
                  "title_only" if title_only else "what": title}
        if where:
            params["where"] = where
        try:
            data = _get(f"https://api.adzuna.com/v1/api/jobs/{country}/search/{page}", params)
        except RuntimeError as e:
            error = str(e)
            break  # keep the pages already fetched
        total = data.get("count", total)
        for j in data.get("results", []):
            found.append({
                "id": str(j.get("id")),
                "title": re.sub("<[^>]+>", "", j.get("title") or ""),
                "company": (j.get("company") or {}).get("display_name") or "Unknown",
                "location": (j.get("location") or {}).get("display_name") or "",
                "description": (j.get("description") or "")[:600],
                "salary_min": j.get("salary_min"), "salary_max": j.get("salary_max"),
                "predicted": str(j.get("salary_is_predicted")) == "1",
                "created": j.get("created") or "", "url": j.get("redirect_url") or "",
            })
        if len(data.get("results", [])) < 50:
            break
    summary = f"{len(found)} postings fetched, {total} total matches. {error or ''}"
    return summary, {"postings": found, "total": total, "error": error}
