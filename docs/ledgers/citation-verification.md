# Citation verification ledger (2026-11-17)

| Key | Status | Evidence |
|---|---|---|
| xia2025agentless | Verified (venue, authors); DOI 10.1145/3715754 from aggregator, confirm on ACM DL before submission | conf.researchr.org FSE 2025 program; arXiv:2407.01489 |
| wang2020apr | Verified (ASE 2020, authors, DOI 10.1145/3324884.3416590) | ASE 2020 program; author PDF |
| kerby2014rank | Could not verify online -> removed; rank-biserial r defined in text instead | web search returned no record |
| Classic references (TSE/TOSEM/ICSE/FSE/ISSTA, e.g. zeller2002ddmin, rothermel1997safe, ren2004chianti, legoues2012genprog) | Metadata from author knowledge; to be cross-checked against DOIs before submission | -- |
| miniswe2025, chowdhury2024verified | Web resources; URLs accessed 2026-11-17 | -- |

## v4 related-work additions (2026-11-25)

Method: Scopus Search API (12 thematic queries, COMP subject area, 2009-2026; log in
`results/processed/revision/related_work/scopus_search.json`), plus candidates supplied by the author.
Every entry added to `docs/JSS/v4/references.bib` was verified by DOI against Crossref (authors, venue,
volume, pages, year) or, for preprints, against the arXiv API. Abstracts used for the comparisons are in
`related_work/abstracts.txt` (arXiv) and `related_work/abstracts_s2.txt` (Semantic Scholar).

Corrections to author-supplied metadata: UTANGO is ESEC/FSE 2022 (not 2024); "A human study of patch
maintainability" is ISSTA 2012 (not 2014); VarFix is ESEC/FSE 2021; Ginelli et al. EMSE is 2022 (vol. 27);
Ye et al. EMSE is 2021 (vol. 26); Lou et al. TOSEM is 2024 (vol. 33); AtomicCommitBench is a 2026 preprint;
CLUSTERCHANGES (Barnett et al.) is ICSE 2015 and was already cited (barnett2015untangle).

Not added (out of scope for edit-level patch analysis): ContraFix (vulnerability repair), DDOR (LLM
over-refusal), AtPatch (transformer hot-fixing), LLM diagnosis of integration test failures at Google,
Gin transformation landscapes, ACDC, QuixBugs study, repair-space shaping, Self-Boosted APR, Phung et al.
(IEEE Access). Not added (could not verify metadata): Lahiri et al., FMCAD 2024 (Crossref DOI not resolvable);
nl2postcond (FSE 2024) covers the topic instead.
