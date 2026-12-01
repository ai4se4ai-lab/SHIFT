"""Supplementary IEEE Xplore search with the mapping's 13 queries (Q1-Q8, N1-N5).
Key is read from the IEEE_API_KEY environment variable and never written to disk."""
import json, os, urllib.parse, urllib.request, urllib.error, datetime, pathlib, time, sys
OUT = pathlib.Path(__file__).parent
KEY = os.environ["IEEE_API_KEY"]
API = "https://ieeexploreapi.ieee.org/api/v1/search/articles"
qs = [(q["id"], q["openalex"]) for q in json.load(open(OUT.parent / "slr/protocol.json"))["queries"]]
qs += [(q["query_id"], q["query"]) for q in json.load(open(OUT.parent / "ieee_supplement/search_log.json")) if q["query_id"].startswith("N")]
log = []
for qid, q in qs:
    rows, start, total = [], 1, None
    while True:
        params = {"querytext": q, "start_year": 2009, "end_year": 2026, "max_records": 200, "start_record": start, "format": "json"}
        url = API + "?" + urllib.parse.urlencode({**params, "apikey": KEY})
        for attempt in range(5):
            try:
                d = json.load(urllib.request.urlopen(url, timeout=90)); break
            except urllib.error.HTTPError as e:
                print(qid, "HTTP", e.code, e.headers.get("X-Error-Detail-Header"), file=sys.stderr); time.sleep(5 * (attempt + 1))
        total = d.get("total_records", 0); arts = d.get("articles", [])
        rows += arts; start += 200
        time.sleep(0.5)
        if not arts or start > min(total, 400): break
    with open(OUT / f"raw/{qid}.jsonl", "w") as fh:
        for r in rows: fh.write(json.dumps(r) + "\n")
    log.append({"utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "source": "ieee_xplore", "query_id": qid, "querytext": q,
                "params": {"start_year": 2009, "end_year": 2026}, "total": total, "retrieved": len(rows), "cap": 400,
                "truncated": total > 400, "credential": "apikey query parameter (redacted)"})
    print(qid, total, len(rows), file=sys.stderr)
json.dump(log, open(OUT / "search_log.json", "w"), indent=1)
