# Review protocol, reconstruction, and amendments

Search cutoff for this revision: **2026-11-28** (amendment searches executed 2026-11-29 UTC, results filtered to
publication or posting dates on or before 2026-11-28). Nothing in this file is backdated. No hypothesis about SHIFT
was registered before the review; every requirement derived from the review is a retrospective reconstruction or a
new proposal, as marked in `data/requirements.csv`.

## 1. Historical protocol (as stored, not modified)

Source: `../slr/protocol.json`, `../slr/screen/criteria.json`, `../slr/search_log.json`.

* Goal: classify approaches that decide which parts of a code change are needed, relevant, removable, attributable,
  or behaviour-affecting, and studies that characterise generated patches at content level.
* Five synthesis questions (SRQ1-SRQ5): approaches and classification; evaluation; guarantees and assumptions; agent
  or LLM patches; limitations.
* Window 2009-01 to 2026-11. Sources: Scopus (author key), OpenAlex (title and abstract search), arXiv (keyless).
  Eight query themes (Q1-Q8), cap 400 per query and source (no query reached the cap; largest 323).
* Criteria. Inclusion is a **conjunction** I1 AND I2 AND I3; I1 itself has two **alternative** parts:
  (a) a technique that decides the role of parts of a change, OR (b) an empirical content-level characterisation of
  generated patches. Any of E1-E5 excludes.
* Searches were run on 2026-11-26 (OpenAlex/arXiv 16:47 UTC, Scopus 16:49 UTC).

## 2. Reconstructed historical procedure (from the files, verified this revision)

| Step | What the files show | Verified by |
|---|---|---|
| Identification | 2,502 raw hits (OpenAlex 1,625; arXiv 407; Scopus 470) | `scripts/build_register.py` re-reads `../slr/raw/` |
| Deduplication | DOI, exact normalised title, or fuzzy title (ratio > 0.96); **6 hits without a title were silently skipped** (five issue-level DOIs of IJDMS 2013 and the journal-issue DOI 10.1002/smr.v31.4) | rebuilt ids identical to `../slr/records.jsonl` (1,572) |
| Arithmetic | 2,502 = 1,572 records + 924 duplicates + 6 title-less hits. The stored flow omitted the third term | `generated/dedup_audit.json` |
| Scopus merge | Scopus hits are already in `../slr/raw/scopus__Q*.jsonl` and merged; `../slr_scopus/` is an earlier standalone run and is **not** a separate source | hit-level provenance in `generated/hits.csv` |
| Screeners | A and B were two **AI subagent sessions** (`po-slr-screener`, Claude Code); no model version was recorded; they were instructed not to read each other's files. "final" lines resolve 59 A/B conflicts by the protocol's include-when-unsure rule and 2 full-text conflicts | `~/.cache/paper-orchestra-hpc/agents/po-slr-screener.md`; `../slr/screen/decisions_final.jsonl` |
| Double screening | A screened all 1,572 records; B screened a seeded 20% sample (301) plus the 68-record Scopus round (369 in total); at full text B screened a seeded sample of 49 | `../slr/agreement_*.json` |
| Full text | 245 reports sought; **119 were decided on the abstract** because A could not access the full text (87 of the 167 inclusions) | `full_text_unavailable` flags in `decisions_A.jsonl` |
| Exclusion reasons | Several criteria per record; stored counts (E1 703 etc.) overlap. This revision assigns one primary reason by the precedence E5 > E4 > E3 > W > I3 > I2 > E1 > I1 > E2 | `generated/summary.json` |
| Extraction | One pass per record by A; controlled vocabulary in `../slr/extraction_guide.md` | `../slr/extraction.jsonl` |
| Snowballing | Not performed (OpenAlex quota exhausted) | `../slr/prisma.json` |

## 3. Amendments made in this revision (2026-11-28)

| Id | Amendment | Reason |
|---|---|---|
| AM1 | Canonical register separating hits, records, reports, and studies; stable study id `S:<primary record id>` | double counting of preprint/published and conference/journal versions |
| AM2 | Version rules V1 (preprint and published version = one study), V2 (journal extension with the same core mechanism = one study), V3 (book chapter or tool paper summarising an included technique = one study). Five families, `data/version_links.csv` | 168 reports, 162 historical studies |
| AM3 | Five targeted searches N1-N5 (Scopus, OpenAlex, arXiv; cap 200; no query was truncated, the largest being arXiv N1 with 148 hits, all retrieved) | diagnosed holes: over-editing vocabulary, failure-inducing change isolation, contracts for agent edits, hunk-level necessity, review evidence |
| AM4 | One round of backward and forward snowballing through OpenAlex on six closest works (TRIM, DRA, C2D2, CSlicer, Hashimoto et al. 2018, RECAP). Stopping rule: one round; DRA had no references or citations indexed | snowballing missing in the historical stream |
| AM5 | Known-paper (citation) route: the 41 in-window studies that the v4 manuscript already cites were checked against the register; 7 eligible studies missed by every query were added | search-validity check |
| AM6 | Explicit time-window criterion W (before 2009-01) for amendment records; foundational earlier work is cited as background, not coded | consistency with the stored window |
| AM7 | Screener C = this revision's session (Claude Code, model claude-opus-5-5) for amendment screening, full-text verification, faceted coding, and one recorded correction of a historical decision (Rondon et al. 2025: I1 exclusion inconsistent with I1 part b) | provenance |
| AM8 | Evidence tiers: FT-verified (read this revision, with locator), historical-full-text (A reported full-text access; not re-verified), abstract-only. Central novelty claims may rest only on FT-verified studies | abstract-level extraction cannot support absence claims |
| AM9 | Faceted taxonomy replaces the priority-based F1-F8 families (`codebook.md`) | F1-F8 mixed subject (agent) with method family and forced an exclusive leaf |

## 4. Access limitations recorded during the revision

* The Elsevier key authorised Scopus search and returned metadata, but full-text retrieval was refused
  (`AUTHENTICATION_ERROR`, HTTP 403) for every Elsevier article tried, including Usman et al. (2017) and Petersen et
  al. (2015). The key is read only from the `ELSEVIER_API_KEY` environment variable and never written to a file.
* Closed full texts (OpenAlex `oa_status` closed and no author copy found): C2D2, Hashimoto et al. 2018, CSlicer,
  Definer, GenSlice, Kawrykow and Robillard 2011, Barnett et al. 2015, Sukkerd et al. 2013, Fry et al. 2012,
  CoCoPat, the ISSRE 2013 failure-inducing-change study, Ralph 2019 (TSE), Wohlin 2014. DEPTEST has a green landing
  page without a retrievable PDF; the Kali study PDF was rate-limited (HTTP 429).
* Four amendment records have neither an abstract nor an accessible full text and remain undetermined.
