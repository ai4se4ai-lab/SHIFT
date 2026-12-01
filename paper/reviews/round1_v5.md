# Review of SHIFT (v5, 51 pp.) for the Journal of Systems and Software

Overall 6/10. Confidence 4/5. Decision field: Accept. In JSS terms this is a major revision. The work is rigorous and unusually candid, but long, repetitive, and its central interpretive claim rests on LLM-only evidence. Scores: Originality 3, Quality 3, Clarity 2, Significance 3, Soundness 3, Presentation 2, Contribution 3. Ethical concerns: none.

The full JSON review is in `round1_v5.json`.

## 1. Top 5 weaknesses

1. **LLM-only validity of the central interpretation (pp.15, 20-21, 32).** "Removable rarely means redundant", "most carry untested behavior" and "a removable role points to a missing test" rest on 152 units coded by two Claude Code sessions. No human verified any code. The same holds for the review's screening and extraction (p.33). Inter-LLM kappa measures consistency, not validity.
2. **No independent validation of the reduced patches (pp.30-31).** The paper never runs the witnesses against held-out or strengthened tests. It never writes the missing obligation to confirm Proposition 1's prediction. It concedes the interpretation is untested. "Removable" thus means only "not needed by the benchmark tests", yet implications for tool builders and maintainers are drawn from it.
3. **The systematic review is weaker than its weight suggests (pp.33-39, App. C).**
   - Both screeners are LLMs, and extraction was single-pass.
   - 119 of 245 full texts were unavailable.
   - Snowballing was not done, and the window starts in 2009.
   - Gaps G1-G5 and the "none combines" claim (p.2, p.38) rest on abstract-level extraction.
   - The review costs about 12 body pages plus 4 appendix pages.
4. **Narrow generalizability, with generally phrased claims.** The study covers two Python repositories, one scaffold family and resolved patches only. The replication reuses the same repositories and scaffold. The judge result ("no LLM judge exceeds MCC 0.46") covers eight open-weight models of at most 30B parameters. Roles are scored against labels produced by the method's own oracle, so "withdrawal experiments are the more reliable signal" (p.30) is true by construction.
5. **Length, repetition and structure.** The body is 39 pages. RQ4 (pp.24-28) bundles seven analyses. Replication, kappa and monotonicity numbers recur 5 to 7 times. Amendment IDs (A18-A21) and process history sit in the prose. Related work is placed after the evaluation, and it duplicates the "concurrent work" paragraph in 4.9.

## 2. Number and claim inconsistencies (both locations)

| # | Item | Location A | Location B |
|---|------|-----------|-----------|
| 1 | Agent-patch studies working below whole-patch level | p.2: "only 12 of those [43] work below the level of the whole patch" | p.34 Table 14: F1 (below whole patch) n = 18; p.35: "all 18 studies" |
| 2 | PRISMA arithmetic | p.34 Fig. 10 and p.44 C.3: 2,502 identified minus 924 duplicates gives 1,578, but 1,572 are "screened" | Same pages: the full-text exclusion reasons (15+54+7+11+1 = 88) differ from "excluded 78". Table 17 (p.44) explains multi-reason counting, but Fig. 10 does not |
| 3 | Best LLM-judge MCC | p.1 abstract: "no LLM judge exceeds ... 0.46" | p.21 and p.22: main three-seed best is 0.42. The 0.46 is a single-seed Mistral value that p.22 says is "not comparable"; the informed variant gives 0.45 |
| 4 | Redundant or leftover share | p.20 Table 6: 8.2% + 0.8% = 9.0% (first coder) | p.21, p.30: "5.7% to 8.9%". Abstract and p.38: "6% to 9%". Minor rounding drift |
| 5 | Same quantity, two interval conventions | p.23 text: official-test detection 31.3% [25.7, 37.3] | p.24 Table 8: [25.9, 37.3]. Combined: 41.4% [35.3, 47.4] vs [35.4, 47.6] |
| 6 | TRIM-style cost vs SHIFT | p.26: TRIM-style "cheaper overall, by 18%" (Table 9: 4,482 vs 5,437) | p.28 Table 12: TRIM-style 6,873 vs SHIFT 9,006 (24% cheaper). LOO-first (6,465) also beats TRIM-style (6,873), which is never stated. The cost bases are not reconciled |
| 7 | Headline agent-vs-reference difference | p.18 text and p.2: 34.1% vs 35.9%, difference −1.8 pp [−8.6, 6.1] | p.18 Table 5 pooled row: −3.3 pp [−10.3, 5.4] (260 matched instances), p = .48. The reader must decide which is the headline |
| 8 | "Preregistered" | p.29 Table 13 caption: "Preregistered decisions" | p.32: "not registered with an external registry"; abstract: "fixed in advance" |
| 9 | "Always withdrawal-minimal" | p.1 abstract and p.38: "always" | p.12 Theorem 1: requires determinism and conclusive final withdrawals. p.28 and p.32: 20 X units and 2 of 3,746 conflicting reruns |
| 10 | Theorem confirmed | p.30: LOO-first "turns Theorem 3(iv) from a hypothesis into a confirmed result" | p.13: Theorem 3(iv) is proved. p.27 and p.28: only a replay on recorded outcomes, with 161 new executions |
| 11 | Strength of novelty/absence claim | p.1 abstract: "few approaches that combine" | p.2: "found none". p.38: "no reviewed approach covers". p.38: SHIFT "does not claim to be the first". The claim strength drifts |
| 12 | "28% fewer executions" | p.1 abstract and p.2: stated without qualification | p.27: replay on recorded outcomes, multi-unit patches only, counts include base and full runs. Table 12 shows 49% only for patches with 9+ units, and 0% saving for 2-unit patches |
| 13 | Table 15 "twelve closest studies" | p.38: twelve studies, with GenSlice discussed as a precedent | p.39: the twelve rows cover 13 studies (SWE-ABS and PROBE merged), and GenSlice is absent |

Spot-checks against `experimental_log.md` found no mismatch for the following. The Sec. 4.9 "5.7 to 8.9%" range is one rounding step from Table 6 (item 4).
- Replication counts: 1,776 and 1,770 patches, 29.1%, +3.3 pp, OR 1.10 and 1.99, 201/95,846, 33 patches, 75 of 76.
- Coder B shares: 5.7%, 22.0%.
- LOO-first counts: 6,465 vs 9,006, 5,885 vs 8,160, 790 of 797.
- Single-revert counts: 125, 113, 238/8,076, 31.9% vs 31.7%.
- SLR counts: 2,502, 924, 1,572, 1,327, 245, 78, 167.

The 19.1% two-unit stratum appears in both campaigns. The log (151/791) supports it, but the coincidence is worth one sentence.

## 3. Readability and flow: 31 concrete examples

Prose semicolons are largely gone. Two remain, both inside proofs (items 24 and 25).

| # | Page | Quoted text | Problem and suggested fix |
|---|------|-------------|---------------------------|
| 1 | 1 | "The reduced patch is always withdrawal-minimal. If adding edits to a passing variant never breaks the contract, it is also inclusion-minimal, and every coupled edit, one needed only together with others, certifies an interaction." | Three formal ideas with an inline definition in one abstract sentence. Replace with: "Under a monotonicity condition the reduced patch is also inclusion-minimal. Edits needed only jointly signal interactions." Drop "always". |
| 2 | 1 | Abstract: "...3,444 ... 73% ... 0.46 ... 99.8% ... 75 of 76 ... 28%" | Six unrelated statistics in 250 words, no one story. Keep three headline results and move MCC, 75 of 76 and 28% to the body. |
| 3 | 2 | "Of 167 included studies, 43 analyze patches ..., and only 12 of those work below the level of the whole patch. Only 13 studies separate goal tests from preservation tests, and 10 state any formal guarantee." | Staccato count list. It is also wrong (18 in Table 14). Fix the number and give it one framing sentence. |
| 4 | 2 | "The admissible variants of a patch are the order ideals of its edit dependency relation, so they are closed under union and intersection..." | Lattice vocabulary in the introduction before the reader knows what an edit unit is. Keep the intuition ("dependencies define which sub-patches are well formed") and move the algebra to Sec. 3. |
| 5 | 2 | "The remaining results concern the theory and the cost of the analysis. The monotonicity condition holds ... A leave-one-out-first strategy ... A diff-only reimplementation ... Supplementary tests ... Finally, the contract language ..." | The results paragraph re-lists the whole evaluation, mixing five unrelated results with no ordering. Cut to a 4-sentence summary and let the contributions list carry the rest. |
| 6 | 3 | "We characterize patch footprints, edit removability and its dependence on patch size, the nature of removable edits, the limits of location rules and LLM judges, the sensitivity of preservation tests, the cost and quality of reduction, and the empirical validity of the monotonicity assumption." | A seven-item list inside one contribution. Reduce to three clauses. |
| 7 | 3 | "Section 5 reports the systematic review and positions the work against it, and Section 6 concludes." | Related work arrives after 28 pages of results, and the roadmap omits the appendices. Move the review (condensed) before Sec. 3, or state why it follows. |
| 8 | 9 | "Because these names suggest more than the tested configurations establish, the rest of the paper uses only the symbols." | Reader burden. N, J, C and U are used bare for 35 pages ("a C role flags...", "role J"). Use the words (needed, alternative, coupled, removable) in the evaluation and discussion. |
| 9 | 13 | "Theorem 3 gives the roles a semantic reading. ... Part (iv) also clarifies ... The most useful consequence, however, holds without the assumption." | Abrupt turn from a proof to a running-example remark and then to Corollary 1, which the reader has not been told is coming. Add one bridging sentence stating what Corollary 1 contributes. |
| 10 | 13-14 | "Table 2 summarizes the guarantees and the empirical checks reported in Section 4." | Table 2 is a theory summary that cites "Table 9", "Table 11", "1,631 of 1,674" and "maximum 256" before any of them is introduced. Move it to the end of Sec. 4.8 or strip the empirical column. |
| 11 | 14 | "Four diagnostic location rules ... Five open-weight LLM judges (...) ... An exploratory variant additionally shows the judges the goal tests ... Three further judges ... were run after the main analysis" | One dense paragraph with four rules, eight judges and three variants. Use a short method table and defer the exploratory judges to the results. |
| 12 | 15 | "A second AI coder, a separate session ..., codes all 152 units independently, and Cohen's κ quantifies the agreement (amendment A20)." | Protocol IDs (A18-A21) occur in running prose at pp.15, 26, 28, 29. Replace with plain wording and list the amendments once in an appendix table. |
| 13 | 16 | "The per-system comparison with reference patches is post hoc. It restricts reference units ..., reports 95% intervals, Bonferroni-adjusted intervals across eight systems, and Holm-adjusted bootstrap p-values. Two further post hoc analyses ..." | Statistical machinery front-loaded in Methods, then re-explained at the results. Say once, where it is first used. |
| 14 | 17 | "Although footprint size shows no general direction, edit location carries information at the system level." | Abrupt pivot. The pages that follow cover Spearman correlations, an instance-level GEE, trajectories and a reconciliation with prior work, which are four topics under one RQ answer. Add subheadings and cut the trajectory proxy, which the text itself calls weak. |
| 15 | 19 | "Patch size organizes removability." (paragraph) | Fourteen sentences carrying more than 20 numerals (19.1, 66.0, 12.3, 61.2, 37, 26, 23, 17, 6.5, [1.2, 13.8], 0.014, 3,243, 243, 1.23, 2.07...). Put the strata in a table. Keep 3 sentences. |
| 16 | 19, 23, 29, 30, 38 | "...the confirmatory replication ... does not reproduce [the agent excess]..." | The same replication result is restated at least seven times (abstract, p.2, p.19, p.23, p.29, p.30, p.38). State it in full once (4.8) and give a pointer elsewhere. |
| 17 | 20 | "The rule-based categories also prove a poor guide to purpose: of the 35 sampled units..." | "also" follows an unrelated sentence about p-values. The "Other behavioral change" row of Table 6 is never discussed beyond one clause. Reorder: table, mechanisms, authorship contrast, rule-based caveat. |
| 18 | 21 | "Reliability of the coding. ... 86.2% ... κ = 0.80 ... 78.3% ... κ = 0.70 ... 92.1% ... κ = 0.84 ... 94.1% ... κ = 0.54 ... 𝜅 = 0.63 ..." | A paragraph of agreement values, repeated at pp.30, 32 and 38. Show a small agreement table, quote only the three load-bearing κ values, and cross-reference. |
| 19 | 23 | "The results establish a gap in evidence about edit contribution and, in most cases, a gap in the tests." | "Gap in the tests" is exactly the untested interpretation the paper admits at p.30. Reword to "possible gap" and cite the caveat. |
| 20 | 23-24 | "The text reports instance-cluster intervals, while Table 8 reports Wilson intervals that treat probes as independent." | Two different intervals for the same quantity force the reader to reconcile them. Pick one convention and footnote the other. |
| 21 | 24-28 | RQ4 "Cost. ... Reduction strategies. ... Closure-free single revert. ... Validity of the monotonicity assumption. ... Reduction quality. ... Leave-one-out first. ... Determinism." | Seven sub-studies under one RQ, with the single-revert paragraph arriving unannounced between a cost table and the monotonicity audit. Split into RQ4 (cost and reduction strategies) and RQ5 (validity of the guarantees). |
| 22 | 26 | "The TRIM-style witness is larger in 13 patches, ... In two further patches it has the same size but different units, and it is smaller in 30 patches, and one of them is sympy__sympy-19783, discussed below. In the other 29, ... Three further witnesses, one larger and two of equal size, are also not closed, which gives the 32 not-closed results" | A chain of overloaded additive clauses with a forward reference. Replace with a small outcome table (larger, same, smaller, closed or not). |
| 23 | 31 | "Relation to concurrent work on agent patches." | This is the related-work discussion repeated from the introduction (p.1) and Sec. 5.2 F1 (p.35). TRIM and the over-editing study are described three times. Describe once and refer back. |
| 24 | 8 | "If S and S′ satisfy that condition, so do S ∪ S′ and S ∩ S′; a family of sets closed under union and intersection is a distributive lattice." | Remaining prose semicolon (in a proof). Use a period. |
| 25 | 12 | "...and none of them is valid; determinism ensures that these verdicts are not artifacts of a particular execution." | Second prose semicolon. Use a period. |
| 26 | 33 | "Under I1, a study is included if it proposes, formalizes, or evaluates a technique ... Under I1, a study is also included if it characterizes ..." | Repeated "Under I1" is confusing. Write "I1 has two parts (a) and (b)". |
| 27 | 35-37 | "SHIFT shares with F1 ... It differs by ...", then the same template for F2 to F8 | Eight identical "shares with / differs" paragraphs read as a template, and each carries long citation lists. Put the comparisons in one table (Table 15 already exists) and keep prose only for F1, F4 and F6. |
| 28 | 36 | "Pârt, achi et al., 2020" | Typographic glitch in the citation (should be Pârțachi). |
| 29 | 38 | "Closely related work on single-block reverts and trajectory-guided minimization does exist." | An orphan one-sentence ending to the conclusion's first paragraph. Attach it to the novelty claim before the "no reviewed approach" sentence. |
| 30 | 38-39 | Conclusion: five paragraphs with 99.8%, 75 of 76, 1,603, 1,725, 94%, 31.7% against 31.9%, 238 of 8,076 | The conclusion re-reports results (including the single-revert numbers) at the length of a results section. Limit it to about 300 words of claims, limits and future work. |
| 31 | 39, 22, 47 | Table 15 headers "Goal/preservationPer-edit"; Fig. 6 labels overlap; references containing "sLR id R40deb00488", "no published version found in Crossref", "Assigned to the 2027 volume" | Layout defects and leaked tooling notes. Widen the columns, redraw Fig. 6 with direct labels, and strip internal annotations from the bibliography. |

## 4. Length and structure for JSS

- **Body.** About 39 pages, 51 with appendices and references. It is not focused. The research content is perhaps 22 pages. JSS asks that material not needed for the claims go to an appendix or the replication package.
- **Move to the replication package or an appendix:**
  - the RQ1 trajectory-exploration proxy, the ρ = −0.83/0.94 correlations and the GEE odds ratio (p.17);
  - the three additional judges, the informed-judge variant and Figure 6 detail (p.22);
  - the TRIM-style per-size analysis and the pyflakes discussion (p.26);
  - Tables 5 and 13 in detail, Table 11 and the per-patch distributions (already App. D);
  - the whole of Sec. 4.3 (also in App. A.1);
  - the 8-paragraph F1-F8 prose (keep Table 14, Table 15 and one paragraph each for F1, F4 and F6);
  - Sec. 3.6 (C5), which is proposed only, and Appendix E, which could be one page or future work.
- **Restructure.**
  - Split RQ4 into two RQs.
  - Move related work before the approach, or merge it into the introduction (the current Sec. 4.9 "concurrent work" paragraph and Sec. 5.2 overlap).
  - Place Table 2 after the evaluation.
- **Repetition across abstract, introduction, discussion and conclusion.** The same findings are told four to seven times (replication non-confirmation, coder agreement ranges, 75 of 76, 99.8%, 28%, 94%). The introduction results paragraph (p.2), Sec. 4.9 and Sec. 6 should each be cut by roughly half, and each key number should be stated at full precision once. The abstract should be about 200 words.

## 5. Is the systematic literature review credible and well integrated?

**Credible in structure, not yet in evidence.**

- *What is good.* The protocol, queries, PRISMA flow, kappa values, taxonomy rules, five gaps with a stated confidence level, and a 12-study positioning table are all present. The paper explicitly refuses to claim novelty over TRIM and the over-editing study, and its own baselines replicate them.
- *Method and limitations.*
  - Both screeners are LLM sessions, and the second screener saw only 20% plus Scopus records. The kappa values (0.80, 0.89) measure model consistency.
  - Extraction was single-pass, and 119 of 245 full texts were missing. So 45 included rows and the Table 14 percentages are abstract-based.
  - Snowballing was skipped, so recall is unmeasured, and the 2009+ window and the "peer-reviewed or 2024+ preprint" rule are restrictive.
  - The OpenAlex title and abstract matching plus the short arXiv queries (for example Q3 and Q7) are narrow. A human check of the 167 against a known reference set would help.
  - The mean quality score (3.34) is reported but unused. The review is partly unreliable by its own admission.
- *Integration.* It is better integrated than typical (gaps map to SHIFT's elements and to RQ4 comparisons). But it sits at the end, it repeats the introduction and 4.9, and the F1-F8 narrative is template-like and long. A short, table-led positioning section before the approach would integrate it better, and the full SLR could go to an appendix or companion paper. Contribution 3 (the taxonomy) is incremental and its value to a reader is mainly the positioning.
- *Novelty claims against the closest studies.*
  - The paper is now measured: not first per-edit counterfactual analysis; novelty is dependency-closed units, goal/preservation split, J and C roles, proofs, add-back.
  - The residual overreach is the "no reviewed approach covers this combination" statement (p.2, p.38), which depends on abstract-level data. Present it as "we found none", with the sensitivity of that claim stated.
  - TRIM is not evaluated as published, and the over-editing 11% vs 29-34% comparison is only qualitatively reconciled. The paper acknowledges both.

## 6. Handling of the replication (post hoc effect that did not replicate)

**Clear and largely consistent, with small residual risks.**

- Abstract: "reproduces this effect but not an agent excess at equal size".
- Sec. 4.5 (p.19): agent excess "unconfirmed exploratory estimate".
- RQ2 answer (p.23) and Table 13 (p.29): R1 and R1b "Not confirmed".
- Sec. 4.9 (p.30): "We therefore draw no conclusion about authorship".
- Conclusion (p.38): "so we do not claim it".

This is exemplary for JSS and one of the paper's best features. Residual issues:

1. "Preregistered" in the Table 13 caption conflicts with p.32 (items 8 above).
2. The main-text suggestion that "removable agent edits are more often behavioral generalizations" (p.30) and Table 6's agent-reference contrast (Fisher p < 0.001) are made from the same exploratory main sample. They were not replicated, since the replication did not code any units. Say so.
3. R3 is "not confirmed" because of a single violating patch, which is conservative and honest. But the headline claim "75 of 76" in the abstract hides the one counterexample, and "a coupled role flags 75 of 76" should be accompanied by "does not detect all interference".
4. The pooled estimate (+4.8 pp, p = 0.067) is described in the right register, but it invites the "trend" reading. Consider dropping it from the body.
5. R4 and R2 "confirmed" sound strong, but they check a pre-planned check and an effect that is arithmetically near-guaranteed (size and removability are linked by construction, since single-unit patches cannot be removable).

## 7. Claims still overstated or unsupported

- "always withdrawal-minimal" (abstract, p.38) vs conditions in Theorem 1 (p.12).
- "turns Theorem 3(iv) from a hypothesis into a confirmed result" (p.30). A proved result cannot be so converted.
- "Counterfactual witnesses succeed where cheaper signals fail" and "Withdrawal experiments are therefore the more reliable signal" (p.30). Circular, since the roles are defined by those same experiments.
- "Removable rarely means redundant" as a flat statement, with only LLM coders and 152 units (13 for redundancy; Wilson 5.1-14.1%). It needs the qualifier at each occurrence (abstract, p.23, p.38).
- "A removable role is therefore best read as a pointer to a missing obligation" (p.38). Interpretation presented as a conclusion.
- "no LLM judge exceeds an MCC of 0.46" (abstract). Eight open-weight models, at most 30B, and the figure is a max over non-comparable seeds.
- "Minimization should not be the default objective" and "A tool that reports removable edits ... is more useful than one that deletes them" (p.31). No user or downstream evaluation supports "more useful".
- "28% fewer executions" without "on recorded outcomes, multi-unit patches" (abstract, p.2, p.38). It is not a live run.
- "Aggregate removability is therefore robust to this choice" (p.31). True for the aggregate on this dataset, but the two error counts (125 and 113) cancelling is partly luck. The paper notes per-unit evidence is not robust.
- Replication "tests stability on new systems", not generality (the paper admits this at p.32), yet the abstract and the conclusion present it as confirmatory evidence of the theory.

## 8. Missing experiments or analyses, prioritized

1. **Independent validation of the coded sample.** At least two human coders on 50-152 units, or on a stratified subsample, including the redundant-versus-generalization boundary. Also human double screening and re-extraction for the review (a 20% subset plus all 45 abstract-only rows). This is the single most important gap.
2. **Behavioral validation of witnesses and removed edits.** Run the reduced patches and the removed groups against strengthened or held-out tests (UTBoost, SWE-ABS, PROBE-style variants, or the preservation envelope reused as an oracle). Complete the test-gap experiment the paper names at p.30: write the missing obligation for a sample of removable edits and show the refined contract retains them (Proposition 1).
3. **Wider external validity.** At least one more repository family or language, or SWE-bench Lite/Multilingual, and a second scaffold family. Include unresolved or partially resolved patches, where review matters most.
4. **Stronger judge baselines.** A frontier model, with and without test execution tools, with the same prompts. Without it the "LLMs cannot replace execution" conclusion is premature.
5. **Function-scoped requires relation.** Rerun the 26 over-approximation cases and the headline removability rates to show the sensitivity of the results to the dependency relation (cheap and decisive for the C-role certificate).
6. **The original TRIM on trajectories.** At least for the subset of systems that publish logs, or a clear statement that the diff-only comparison is the best possible.
7. **Practitioner evidence.** Even a small blinded review task (Study B in Appendix E) or a maintainer interview study with 6-10 developers. Absent this, the implications section should be shortened.
8. **Robustness of the monotonicity audit.** It sees only executed pairs. A targeted random-probe audit over unexecuted closed configurations for a sample of patches would remove the bias caveat.
9. **Housekeeping.** An archival release with a DOI (p.40), and reporting the compute and energy cost.

## 9. Quality relative to a typical first-round JSS submission

Compared with a typical first-round JSS submission, this version is well above the norm in methodological honesty, in the explicitness of formal assumptions, and in reproducibility. It has a confirmatory replication with decision rules fixed in advance, post hoc labelling throughout, an audited exhaustive baseline, and the closest concurrent baselines re-implemented rather than only cited.

It is below the norm in focus and readability:
- The body is much longer than it needs to be.
- The prose is number-dense and repetitive.
- A systematic review with LLM-only screening carries too much weight.
- The key interpretive claim lacks human validation.

Given the evidence, the paper is a solid contribution. I would not reject it, but it needs the major revisions above. I would raise it to 7-8 with a human-validated sample, a behavioral validation of the witnesses, a shortened body (below 30 pages) and a condensed, clearly caveated review.

**Overall 6. Decision: Accept (JSS: major revision).**
