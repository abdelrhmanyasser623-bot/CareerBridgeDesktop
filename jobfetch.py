"""CareerBridge Desktop - optional job fetching from the public Remotive API (needs internet, no API key)."""
import json
import urllib.parse
import urllib.request

TYPES = {"full_time": "Full-time", "part_time": "Part-time", "contract": "Contract", "internship": "Internship",
         "freelance": "Contract"}


def fetch(query, limit=8, timeout=10):
    """Return a list of job dicts for the jobs table. Raises on network errors."""
    url = "https://remotive.com/api/remote-jobs?" + urllib.parse.urlencode({"search": query, "limit": limit})
    req = urllib.request.Request(url, headers={"User-Agent": "CareerBridgeDesktop/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = json.loads(r.read().decode("utf-8"))
    jobs = []
    for j in data.get("jobs", [])[:limit]:
        jobs.append(dict(title=(j.get("title") or "").strip(), company=(j.get("company_name") or "").strip(),
                         location=(j.get("candidate_required_location") or "Remote").strip(),
                         salary=(j.get("salary") or "").strip(),
                         job_type=TYPES.get(j.get("job_type"), "Remote"), status="Saved",
                         posted_date=(j.get("publication_date") or "")[:10], link=j.get("url") or ""))
    return [j for j in jobs if j["title"]]
