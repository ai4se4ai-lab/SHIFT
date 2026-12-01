"""Shared helpers for the v4 taxonomy artifact. Pure standard library."""
import csv, difflib, hashlib, json, re, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]           # paper/literature/v4_taxonomy
SLR = ROOT.parent / "slr"                             # historical review (read-only input)
DATA, GEN, RAW = ROOT / "data", ROOT / "generated", ROOT / "raw"


def rd_jsonl(p):
    p = Path(p)
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def wr_jsonl(p, rows):
    Path(p).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))


def rd_csv(p):
    with open(p, newline="") as f:
        return list(csv.DictReader(f))


def wr_csv(p, rows, fields=None):
    fields = fields or (list(rows[0].keys()) if rows else [])
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({k: ("; ".join(v) if isinstance(v, list) else v) for k, v in r.items() if k in fields})


def norm_title(t):
    """Same normalisation as the historical pipeline (paper-orchestra verify_citations.norm_title):
    NFKD, ASCII fold, drop TeX commands and braces, lower case, non-alphanumerics to one space."""
    t = unicodedata.normalize("NFKD", t or "").encode("ascii", "ignore").decode()
    t = re.sub(r"\\[a-zA-Z]+|[{}$]", "", t)
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def rec_id(r):
    base = (r.get("doi") or "").lower() or norm_title(r.get("title", ""))
    return "R" + hashlib.sha1(base.encode()).hexdigest()[:10]


class Deduper:
    """Re-implementation of the historical dedup rule (slr.py cmd_dedup): DOI match, exact normalised
    title match, or a fuzzy title match (ratio > 0.96, length difference < 6) for titles > 20 chars.
    Records without a title are skipped and counted separately."""

    def __init__(self):
        self.by_doi, self.by_title, self.recs = {}, {}, {}

    def find(self, r):
        nt = norm_title(r["title"])
        rid = self.by_doi.get((r.get("doi") or "").lower()) or self.by_title.get(nt)
        if not rid and len(nt) > 20:
            rid = next((i for t, i in self.by_title.items() if abs(len(t) - len(nt)) < 6
                        and difflib.SequenceMatcher(None, t, nt).ratio() > 0.96), None)
        return rid

    def add(self, r):
        """Returns (record_id, is_new)."""
        rid = self.find(r)
        if rid:
            return rid, False
        rid = rec_id(r)
        self.recs[rid] = r
        self.by_title[norm_title(r["title"])] = rid
        if r.get("doi"):
            self.by_doi[r["doi"].lower()] = rid
        return rid, True
