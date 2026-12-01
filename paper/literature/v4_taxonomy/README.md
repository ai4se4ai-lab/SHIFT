# Evidence-based taxonomy and design requirements for SHIFT (v4 revision)

Supporting artifact for Section 3 ("Evidence-based taxonomy and design requirements") of
`docs/JSS/v4/main.tex`, and for the requirement-status table of its evaluation. Cutoff: **2026-11-28**.

The historical review in `../slr/` is an **input** and is not modified. Everything here either records a decision
made in this revision or is regenerated from inputs by `scripts/run_all.sh` (standard-library Python 3).

## Read first

| File | What it is |
|---|---|
| `protocol_amendments.md` | historical protocol, reconstructed procedure (including the six title-less hits), amendments AM1-AM9, access limitations |
| `codebook.md` | facets, categories, decision rules, examples and counterexamples, missing-data rules, revisions, validation |
| `verification_report.md` | resolved discrepancies, checks run, and the scientific limitations that remain |
| `outstanding_validation.md` | executable protocols OV1-OV4 for the requirements that current evidence does not support |

## Data recorded in this revision (`data/`)

| File | Schema (columns or keys) |
|---|---|
| `search_log_v4.jsonl` | one line per request: `utc, source, query_id or seed, http, url(_without_key)`; summary lines add `total_hits, retrieved, cap, truncated` or `backward_refs_listed, forward_citing`. The Elsevier key is never logged |
| `decisions_v4_title_abstract.jsonl` | `id, stage, decision (include/exclude/maybe), criteria, reason, screener (C), basis, title, year, query_ids, utc` |
| `decisions_v4_full_text.jsonl` | `id, stage, decision (include/not_retrieved), evidence_tier, locator, reason, screener, utc`; `correction_of` marks the one correction of a historical decision |
| `version_links.csv` | `report_id, study_key, role (primary/secondary), rule (V1-V3), reason` |
| `extraction_v4_new.jsonl` | extraction rows for the 21 studies added or corrected in this revision, same vocabulary as `../slr/extraction.jsonl` |
| `verification.csv` | full-text verification in long form: `study_key, record_id, version, capability (K1-K13 or ALL), state (P/C/A/NR/I), locator, evidence_note, interpretation` |
| `coding_overrides.csv` | rule applications to studies that were not verified in full text |
| `second_pass_sample.json`, `second_pass_codes.csv` | seeded stratified sample and the independent second-pass codes |
| `findings.csv`, `gaps.csv`, `established_properties.csv`, `requirements.csv`, `traceability.csv`, `decision_log.csv`, `claim_ledger.csv`, `evaluation_inventory.csv`, `methodological_sources.csv` | synthesis registers written by `scripts/registers.py`; ids F*, G*, P*, R*, X*, D*, CL*, A*/OV* are stable and cross-checked |
| `starting_state.sha256` | hashes of `docs/JSS/v4/main.tex` and `references.bib` before this revision |

## Regenerated files (`generated/`)

| File | Content |
|---|---|
| `hits.csv` | every hit with stream, source, query, and `hit_status` (new_record, duplicate, known_historical, skipped_no_title) |
| `records_v4.jsonl` | bibliographic records with source and query membership and streams |
| `decision_ledger.csv` | per record: A, B, final, and C decisions by stage, full-text access flag, evidence tier, status, primary exclusion reason, correction flag |
| `study_register.csv` | stable study ids `S:<primary record id>`, linked reports, evidence tier |
| `coding_matrix.csv` | facet values per study plus capability states `cap_K1..cap_K13` |
| `verification_corrections.csv` | coded values changed by full-text verification or rule M1 |
| `summary.json` | every count used in the manuscript (flow, facets, cells, tiers, second-pass agreement, failed checks) |
| `review_macros.tex` | the same counts as TeX macros (the manuscript inlines them to keep its two-file form) |
| `known_paper_recall.csv`, `dedup_audit.json`, `checks.json` | search-validity check, dedup reconstruction, build checks |

## Raw evidence (`raw/`)

Search and snowballing responses of the amendment stream (`<source>__N<k>.jsonl`, `snowball_<direction>__<seed>.jsonl`,
`known__K.jsonl`). Full texts were read from open-access copies (arXiv or author or publisher pages) and are **not**
redistributed; `verification.csv` gives version identifiers and locators.

## Reproduce

```bash
cd paper/literature/v4_taxonomy/scripts
./run_all.sh            # no network needed; ends with "58 of 58 manuscript checks passed"
# optional, needs network and ELSEVIER_API_KEY in the environment (never in a file under version control):
#   python3 search_v4.py searches && python3 search_v4.py snowball
```

## Roles

Screeners A and B (historical) and coder C (this revision, Claude Code with model claude-opus-5-5) are AI sessions.
No human has screened, coded, or verified these decisions. Agreement values in this artifact are AI-AI consistency
checks, not human inter-rater reliability.
