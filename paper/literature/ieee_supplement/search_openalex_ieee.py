"""Supplementary search: the mapping's OpenAlex queries restricted to IEEE-published works.
Used because the IEEE Xplore API key returned ERR_403_DEVELOPER_INACTIVE (2026-11-30)."""
import json, urllib.parse, urllib.request, urllib.error, datetime, pathlib, sys, time
OUT = pathlib.Path(__file__).parent
IEEE = "P4310319808"
prot = json.load(open(OUT.parent / "slr/protocol.json"))
qs = [(q["id"], q["openalex"]) for q in prot["queries"]]
# amendment queries N1-N5 from the v4 search log
seen = set()
for l in open(OUT.parent / "v4_taxonomy/data/search_log_v4.jsonl"):
    d = json.loads(l)
    if d.get("source") == "openalex" and "url" in d and d["query_id"] not in seen:
        seen.add(d["query_id"])
        f = urllib.parse.parse_qs(urllib.parse.urlparse(d["url"]).query)["filter"][0]
        qs.append((d["query_id"], f.split("title_and_abstract.search:")[1].split(",from_publication_date")[0]))
log = []
for qid, q in qs:
    filt = f"title_and_abstract.search:{q},from_publication_date:2009-01-01,to_publication_date:2026-11-28,primary_location.source.publisher_lineage:{IEEE}"
    cursor, rows = "*", []
    while cursor and len(rows) < 400:
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": filt, "per-page": 100, "cursor": cursor,
              "select": "id,doi,title,publication_year,primary_location,abstract_inverted_index,type,cited_by_count"})
        for attempt in range(8):
            try:
                d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "slr-supplement/1.0"}), timeout=60)); break
            except urllib.error.HTTPError as e:
                if e.code != 429: raise
                time.sleep(5 * (attempt + 1))
        time.sleep(1.5)
        rows += d["results"]; cursor = d["meta"].get("next_cursor")
        total = d["meta"]["count"]
        if not d["results"]: break
    with open(OUT / f"raw/{qid}.jsonl", "w") as fh:
        for r in rows: fh.write(json.dumps(r) + "\n")
    log.append({"utc": datetime.datetime.now(datetime.timezone.utc).isoformat(), "query_id": qid, "query": q, "publisher": IEEE, "total": total, "retrieved": len(rows)})
    print(qid, total, len(rows), file=sys.stderr)
json.dump(log, open(OUT / "search_log.json", "w"), indent=1)
