#!/usr/bin/env python3
"""Amendment searches (v4 taxonomy revision, 2026-11-28) and citation snowballing.

Writes raw hits to ../raw/ and one log line per request to ../data/search_log_v4.jsonl.
The Elsevier key is read from the ELSEVIER_API_KEY environment variable and sent only in
the X-ELS-APIKey header. It is never written to any file; logged URLs contain no key.

Usage:
  ELSEVIER_API_KEY=... python3 search_v4.py searches      # Scopus + OpenAlex + arXiv queries
  python3 search_v4.py snowball                          # OpenAlex backward/forward snowballing
"""
import json, os, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "raw"; RAW.mkdir(exist_ok=True)
LOG = ROOT / "data" / "search_log_v4.jsonl"
UA = {"User-Agent": "research-literature-audit/1.0"}
CUTOFF = "2026-11-28"

# Amendment queries. Each targets a coverage hole diagnosed in the historical protocol (see
# protocol_amendments.md, AM3). Scopus syntax mirrors the historical filters.
QUERIES = [
    {"id": "N1", "hole": "agent over-editing vocabulary absent from Q5",
     "scopus": 'TITLE-ABS-KEY(("over-edit*" OR "unneeded edit*" OR "unnecessary code" OR "code bloat" OR "patch verbosity" OR "verbose patch*" OR "residual edit*") AND (patch OR patches OR "code change*" OR agent*))',
     "openalex": '("over-editing" OR "over-edit" OR "unneeded edits" OR "unnecessary code" OR "patch verbosity" OR "verbose patches") AND (patch OR patches OR agent OR agents)',
     "arxiv": '(abs:"over-editing" OR abs:"unneeded edits" OR abs:"unnecessary edits" OR abs:verbosity OR abs:"code slop") AND (abs:agent OR abs:patch)'},
    {"id": "N2", "hole": "failure-inducing change isolation not matched by Q1",
     "scopus": 'TITLE-ABS-KEY(("failure-inducing change*" OR "failure inducing change*" OR "bug-inducing change*" OR "regression-inducing") AND (isolat* OR minimi* OR reduc* OR "delta debugging"))',
     "openalex": '("failure-inducing changes" OR "failure inducing changes") AND (isolation OR minimization OR "delta debugging")',
     "arxiv": 'abs:"failure-inducing" AND (abs:change OR abs:changes)'},
    {"id": "N3", "hole": "contracts or specifications constraining agent edits (G7 searched directly)",
     "scopus": 'TITLE-ABS-KEY(("behavioral contract*" OR "executable specification*" OR "task specification*" OR "edit boundar*" OR "change contract*") AND ("coding agent*" OR "LLM-generated" OR "program repair" OR "code generation") AND (patch* OR repositor* OR edit*))',
     "openalex": '("behavioral contract" OR "executable specification" OR "edit boundary" OR "boundary contracts") AND ("coding agent" OR "coding agents" OR "program repair")',
     "arxiv": '(abs:contract OR abs:"executable specification") AND (abs:"coding agent" OR abs:"coding agents") AND (abs:patch OR abs:repository)'},
    {"id": "N4", "hole": "hunk/edit-level necessity by test execution (wording not covered by Q1/Q5)",
     "scopus": 'TITLE-ABS-KEY((hunk* OR "edit unit*" OR "change element*" OR "atomic change*") AND (necess* OR relevan* OR irrelevan* OR essential) AND (test* OR execut*) AND (patch* OR commit*))',
     "openalex": '(hunk OR hunks OR "change elements") AND (necessary OR relevant OR irrelevant OR essential) AND (tests OR execution) AND (patch OR commit)',
     "arxiv": '(abs:hunk OR abs:hunks) AND (abs:necessary OR abs:irrelevant OR abs:essential) AND (abs:test OR abs:tests)'},
    {"id": "N5", "hole": "review/explanation evidence for generated patches (C5 driver)",
     "scopus": 'TITLE-ABS-KEY(("patch explanation*" OR "explain* patch*" OR "review* agent* patch*" OR "agent-generated pull request*" OR "AI-generated pull request*") AND (review* OR accept* OR maintain*))',
     "openalex": '("patch explanation" OR "explaining patches" OR "agentic pull requests" OR "agent-generated pull requests") AND (review OR acceptance)',
     "arxiv": '(abs:"agentic pull requests" OR abs:"agent-generated pull requests" OR abs:"patch explanation") AND abs:review'},
]
SCOPUS_FILTER = " AND PUBYEAR > 2008 AND LANGUAGE(english) AND SUBJAREA(COMP) AND (DOCTYPE(ar) OR DOCTYPE(cp) OR DOCTYPE(re))"
MAX = 200


def log(entry):
    with LOG.open("a") as f:
        f.write(json.dumps(entry) + "\n")


def get(url, headers=None, tries=3):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={**UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            err = e.code
            if e.code in (400, 401, 403, 404):
                return e.code, None
        except Exception as e:
            err = str(e)
        time.sleep(3 * (i + 1))
    return err, None


def norm(r):
    return {k: r.get(k) for k in ("title", "year", "date", "authors", "venue", "doi", "abstract",
                                  "openalex_id", "scopus_eid", "arxiv_id", "source", "query_id",
                                  "doctype", "referenced_works", "citations", "origin")}


def scopus(q, key):
    out, start, total = [], 0, None
    while True:
        url = ("https://api.elsevier.com/content/search/scopus?" +
               urllib.parse.urlencode({"query": q["scopus"] + SCOPUS_FILTER, "count": 25, "start": start,
                                       "field": "dc:title,prism:doi,prism:coverDate,dc:creator,prism:publicationName,eid,subtypeDescription,citedby-count"}))
        code, body = get(url, {"X-ELS-APIKey": key, "Accept": "application/json"})
        log({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": "scopus", "query_id": q["id"],
             "start": start, "http": code, "url_without_key": url, "credential": "X-ELS-APIKey header (redacted)"})
        if body is None:
            break
        sr = json.loads(body)["search-results"]
        total = int(sr.get("opensearch:totalResults", 0))
        for e in sr.get("entry", []):
            if "error" in e:
                continue
            out.append(norm({"title": e.get("dc:title"), "doi": (e.get("prism:doi") or "").lower() or None,
                             "date": e.get("prism:coverDate"), "year": int((e.get("prism:coverDate") or "0")[:4]) or None,
                             "authors": [e["dc:creator"]] if e.get("dc:creator") else [],
                             "venue": e.get("prism:publicationName"), "scopus_eid": e.get("eid"),
                             "doctype": e.get("subtypeDescription"), "citations": int(e.get("citedby-count") or 0),
                             "source": "scopus", "query_id": q["id"], "origin": "database:v4"}))
        start += 25
        if start >= min(total, MAX):
            break
        time.sleep(1)
    return total, out


def inv_abstract(ii):
    if not ii:
        return ""
    pos = sorted((p, w) for w, ps in ii.items() for p in ps)
    return " ".join(w for _, w in pos)


def oa_rec(w, qid, origin):
    return norm({"title": w.get("title"), "year": w.get("publication_year"), "date": w.get("publication_date"),
                 "authors": [a["author"]["display_name"] for a in w.get("authorships", [])],
                 "venue": ((w.get("primary_location") or {}).get("source") or {}).get("display_name"),
                 "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower() or None,
                 "abstract": inv_abstract(w.get("abstract_inverted_index")), "openalex_id": w.get("id"),
                 "doctype": w.get("type"), "referenced_works": w.get("referenced_works") or [],
                 "citations": w.get("cited_by_count"), "source": "openalex", "query_id": qid, "origin": origin})


def openalex(q):
    out, cursor, total = [], "*", None
    while cursor and len(out) < MAX:
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
            "filter": f"title_and_abstract.search:{q['openalex']},from_publication_date:2009-01-01,to_publication_date:{CUTOFF}",
            "per-page": 100, "cursor": cursor})
        code, body = get(url)
        log({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": "openalex", "query_id": q["id"],
             "http": code, "url": url})
        if body is None:
            break
        js = json.loads(body); total = js["meta"]["count"]
        out += [oa_rec(w, q["id"], "database:v4") for w in js["results"]]
        cursor = js["meta"].get("next_cursor") if js["results"] else None
        time.sleep(1)
    return total, out[:MAX]


def arxiv(q):
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": q["arxiv"], "start": 0, "max_results": MAX, "sortBy": "submittedDate"})
    code, body = get(url)
    log({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": "arxiv", "query_id": q["id"],
         "http": code, "url": url})
    out, total = [], None
    if body:
        m = re.search(r"<opensearch:totalResults[^>]*>(\d+)<", body); total = int(m.group(1)) if m else None
        for e in body.split("<entry>")[1:]:
            g = lambda k: re.sub(r"\s+", " ", (re.search(f"<{k}>(.*?)</{k}>", e, re.S) or [None, ""])[1]).strip()
            pub = g("published")
            if pub[:10] > CUTOFF:
                continue
            aid = re.search(r"arxiv.org/abs/([^<]+)</id>", e).group(1)
            out.append(norm({"title": g("title"), "abstract": g("summary"), "date": pub[:10], "year": int(pub[:4]),
                             "authors": re.findall(r"<name>(.*?)</name>", e), "arxiv_id": aid,
                             "doi": "10.48550/arxiv." + re.sub(r"v\d+$", "", aid), "venue": "arXiv",
                             "source": "arxiv", "query_id": q["id"], "origin": "database:v4"}))
    return total, out


def cmd_searches():
    key = os.environ.get("ELSEVIER_API_KEY")
    for q in QUERIES:
        for src, fn in (("scopus", None), ("openalex", openalex), ("arxiv", arxiv)):
            if src == "scopus":
                if not key:
                    log({"source": "scopus", "query_id": q["id"], "note": "ELSEVIER_API_KEY not available"}); continue
                total, rows = scopus(q, key)
            else:
                total, rows = fn(q)
            (RAW / f"{src}__{q['id']}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            log({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": src, "query_id": q["id"],
                 "query": q[src], "hole": q["hole"], "total_hits": total, "retrieved": len(rows),
                 "cap": MAX, "truncated": (total or 0) > len(rows), "summary": True})
            print(src, q["id"], total, len(rows), flush=True)


# Snowballing seeds: the closest verified works (Section 5 of protocol_amendments.md).
SEEDS = {"TRIM": "10.48550/arxiv.2607.18161", "DRA": "10.48550/arxiv.2611.34875",
         "C2D2": "10.1145/3650212.3652129", "CSlicer": "10.1109/tse.2017.2664824",
         "Hashimoto2018": "10.1145/3236024.3236047", "RECAP": "10.48550/arxiv.2608.13292"}


def cmd_snowball():
    for name, doi in SEEDS.items():
        code, body = get("https://api.openalex.org/works/doi:" + doi)
        log({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": "openalex-snowball",
             "seed": name, "step": "resolve", "http": code})
        if not body:
            continue
        w = json.loads(body); wid = w["id"].rsplit("/", 1)[1]
        back = w.get("referenced_works") or []
        rows = []
        for i in range(0, len(back), 50):
            ids = "|".join(x.rsplit("/", 1)[1] for x in back[i:i + 50])
            c2, b2 = get("https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": f"openalex:{ids}", "per-page": 50}))
            if b2:
                rows += [oa_rec(x, f"SB-{name}", f"snowball:backward:{name}") for x in json.loads(b2)["results"]]
            time.sleep(1)
        fwd, cursor = [], "*"
        while cursor:
            c3, b3 = get("https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": f"cites:{wid}", "per-page": 100, "cursor": cursor}))
            if not b3:
                break
            js = json.loads(b3); fwd += [oa_rec(x, f"SF-{name}", f"snowball:forward:{name}") for x in js["results"]]
            cursor = js["meta"].get("next_cursor") if js["results"] else None
            time.sleep(1)
        fwd = [r for r in fwd if (r.get("date") or "9999") <= CUTOFF]
        (RAW / f"snowball_backward__{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        (RAW / f"snowball_forward__{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in fwd))
        log({"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "source": "openalex-snowball", "seed": name,
             "seed_openalex": wid, "round": 1, "backward_refs_listed": len(back), "backward_resolved": len(rows),
             "forward_citing": len(fwd), "summary": True})
        print(name, wid, len(back), len(rows), len(fwd), flush=True)


if __name__ == "__main__":
    {"searches": cmd_searches, "snowball": cmd_snowball}[sys.argv[1]]()
