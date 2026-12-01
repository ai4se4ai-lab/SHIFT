# IEEE-published studies: supplementary search (2026-11-30)

> Superseded by `../ieee_xplore/`, a direct IEEE Xplore search run once the API key became active (2026-11-30).

**This is not an IEEE Xplore search.** The IEEE Xplore Metadata API key supplied for this
revision returned `HTTP 403 ERR_403_DEVELOPER_INACTIVE` ("Account Inactive") on every request
(2026-11-30). As a fallback, the mapping's own OpenAlex queries (Q1–Q8 from `../slr/protocol.json`,
N1–N5 from `../v4_taxonomy/data/search_log_v4.jsonl`) were rerun with the filter
`primary_location.source.publisher_lineage:P4310319808` (IEEE), same date window.

| File | Content |
|---|---|
| `search_openalex_ieee.py` | Runs the 13 queries; writes `raw/<query>.jsonl` and `search_log.json` |
| `dedup.py` | Deduplicates hits and matches them to the register and to `docs/JSS/v4/references.bib`; writes `hits.jsonl` |
| `selected_metadata.json` | OpenAlex metadata of the studies added to the manuscript's related work |

## Result

* 223 hits, 208 unique. All 208 were already among the mapping's screened records, and 35 are included studies.
  This is expected, because the same OpenAlex queries produced the original records. It is **not** evidence
  about IEEE Xplore coverage, and the manuscript makes no such claim. Its threat that IEEE Xplore and the
  ACM Digital Library were not searched directly still stands.
* Of the 35 included IEEE studies, 10 were already cited. Twelve of the remaining 25 were added to the
  related work of `docs/JSS/v4/main.tex` (keys `yu2012coverage`, `wang2019alignment`, `muylaert2018untangling`,
  `guo2017chgcutter`, `jin2026untcc`, `zhou2024llm4patchcorrect`, `molina2024fixcheck`, `le2018overfitting`,
  `yang2020plausible`, `albataineh2025interaction`, `shaw2026backpressure`, `shi2025microscope`).
  Their descriptions are based on abstracts, not full texts.
* Not added: ICST 2026 "Improving Automated Patch Correctness Assessment by Designing LLM-Based Oracles"
  (an author name is recorded only in Hangul in OpenAlex and could not be verified).

The mapping counts (182 studies, Figure 1) are unchanged, because no new study entered the register.
