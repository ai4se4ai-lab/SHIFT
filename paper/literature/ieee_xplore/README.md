# Post-cutoff IEEE Xplore check (2026-11-30)

The mapping's 13 queries (Q1–Q8 from `../slr/protocol.json`, N1–N5 from the v4 amendment log) were run on the
IEEE Xplore Metadata API, years 2009–2026, at most 400 records per query (no query reached the cap).
The API key was read from the `IEEE_API_KEY` environment variable and is not stored in any file.

| File | Content |
|---|---|
| `search_ieee_xplore.py` | Runs the queries; writes `raw/<query>.jsonl` and `search_log.json` |
| `dedup.py` | Deduplicates by DOI and article number and matches hits to the screened records by DOI or normalized title; writes `hits.jsonl` |
| `screening_new_records.csv` | Title-and-abstract decision with criterion for each of the 58 new records |

## Result

* 301 hits, 286 unique records. 228 were already among the mapping's screened records; 47 of these are reports of included studies.
* 58 new records: 57 excluded (I1 33, E1 19, E3 4, E2 1), 1 eligible: Yi et al., ICSE 2015,
  "A Synergistic Analysis Method for Explaining Failed Regression Tests" (10.1109/ICSE.2015.46).
* Generic change impact analysis was excluded under I1, consistent with the historical stream, which excluded 61 of 66 such records.
* The eligible study entered the register (cutoff 30 November 2026, 184 studies) through the digital-library stream
  (`../v4_taxonomy/scripts/import_dl_decisions.py`). It falls under "Change reduction and isolation" and changes no gap.
* In the unified pipeline, one further record (ICCAD-2012 CAD contest, 10.1145/2429384.2429455) counts as new, because
  this check had matched it to the stand-alone Scopus run outside the register; it is excluded (E1) in
  `../v4_taxonomy/data/dl_screening_supplement.csv`.
* Screener: Claude Code (claude-opus-5-5), single screener, title and abstract; no second screener for this check.
