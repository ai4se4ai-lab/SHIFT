# Review (round 0, v4): SHIFT - Governing Agent-Generated Patches through Behavioral Contracts and Counterfactual Change Analysis

Target venue: Journal of Systems and Software (research paper). Reviewer inputs: compiled PDF (40 pp.) and venue guidelines only.

**Overall:** 5/10  |  **Decision:** Reject  |  **Confidence:** 4/5

Originality 2/4 · Quality 2/4 · Clarity 2/4 · Significance 3/4 · Soundness 2/4 · Presentation 2/4 · Contribution 2/4 · Ethical concerns: False

> Equivalent to a JSS 'major revision' bordering on reject-and-resubmit: the method and dataset are valuable, but the headline qualitative claims rest on unverified AI coding and post hoc analyses, the governance/DSL contributions are unevaluated, and the manuscript is ~30-40% too long with heavy repetition.

## Summary

The manuscript presents SHIFT, a contract-relative counterfactual analysis of the edits in a test-passing patch. A patch is split into hunk-level edit units with a name-based 'requires' relation; admissible variants are the dependency-closed sets (order ideals). SHIFT runs leave-one-out withdrawals plus a closure-aware ddmin with a final withdrawal pass, returns a passing 'witness', and assigns each unit a role (N/J/C/U/X). A small formal model proves withdrawal minimality unconditionally and, under a monotonicity assumption, inclusion minimality and a semantics for the roles; coupled (C) units certify violations of the assumption. A preservation 'envelope' of import-selected supplementary tests with add-back experiments probes regressions, and a small DSL (SHIFT-INTENT) renders contracts. The evaluation on SWE-bench Verified covers (RQ1) a footprint comparison of 22,954 patches from 46 mini-swe-agent systems vs. reference patches; (RQ2) counterfactual roles for 1,379 resolved agent patches from eight systems and 295 reference patches on Django/SymPy, size-adjusted comparisons, a 152-unit coding sample of removable edits (coded by an AI tool), and location rules / small open-weight LLM judges; (RQ3) envelope sensitivity on 249 semantic and 249 neutral injected probes; (RQ4) cost, a diff-only TRIM-style reimplementation, a post hoc monotonicity audit, and exhaustive minimum-cardinality checks. Headline findings: agent patches are not systematically broader; ~34-36% of conclusive source edits are removable in both groups; patch size dominates removability; most removable edits carry untested behaviour rather than residue; cheaper signals reach MCC <= 0.46.

## Strengths

1. Clear and important problem for JSS readers: what each edit in a passing (agent) patch contributes, separated from whole-patch correctness and reference similarity. The running example (django__django-13297, Section 2.4, Listing 1, Table 1) is real, well chosen and carried consistently through C1-C5.
2. The formal model (Lemma 1, Theorems 1-3, Corollary 1, Table 2) is clean, correct as far as I could check, and honestly scoped: it states which guarantees are unconditional, which need monotonicity, and that minimum cardinality is not guaranteed. Linking each guarantee to an empirical check (Table 2) is good practice.
3. Unusually candid reporting: negative prespecified outcomes are reported as such (H2 not met for any source metric, H3 not supported), post hoc analyses are labelled in Table 3 and Section 4.11, deviations from protocol (pooled GEE) are disclosed, and a defect in the exhaustive baseline is documented and corrected.
4. The RQ1 reconciliation with prior work (Section 4.4, 'Reconciling RQ1...') is a genuinely useful contribution: replicating the aggregate summed-churn construct and showing that the reported +2,201% excess is driven by auxiliary files (73.3% of agent churn) and a heavy tail (top 1% = 49.2% of source churn), while the median paired ratio is 1.
5. The size analysis (Figure 4, size-standardized difference, GEE with OR 2.07 per doubling of size) is an important methodological lesson for anyone comparing agent vs. human patches, and is well presented.
6. Statistical hygiene is generally good: instance-cluster bootstrap, matched-reference comparisons per system (Figure 3), Holm/Bonferroni adjustments, McNemar for paired detection, honest neutral-probe upper bound.
7. A head-to-head comparison with a TRIM-style search under one oracle (Table 9, Figure 10) with a nuanced reading (cheaper on large patches, 3 witnesses relying on undefined names, 26 cases revealing an over-approximating relation in SHIFT).
8. Scale of the execution campaign (1,674 patches, 11,517 executed closed configurations, 3,746 repeated configurations) and a detailed replication-package description.

## Weaknesses

1. [Critical - evidence base of the headline claim] The most quotable result of the paper (abstract, Intro, Discussion 'Removable edits mostly reveal test gaps, not junk', Implications, Conclusion): ~9% redundant/leftover, ~63% behavioural value, 29% required by the issue, rests entirely on a 152-unit sample coded by a single AI coder (Claude Code, Section 4.1 p.16), which the author has explicitly not verified (Declaration on AI, p.37; Section 4.11 p.32: 'the codes still need verification by the author and a second human coder ... before they can be treated as established'). The abstract calls it 'a blinded coding' without saying it is AI-performed and unverified. The same tool also wrote the analysis scripts and edited the manuscript, so 'blinded' is weak (authorship is also inferable from style, as admitted). A JSS reviewer cannot accept a headline finding that the author has not validated. Two independent human coders with Cohen's/Krippendorff's agreement on (at least) this sample are mandatory, and the abstract/discussion must be reworded until then.
2. [Critical - confirmatory vs. exploratory] Both prespecified confirmatory hypotheses fail (H2 for every source metric; H3). Every positive storyline of the paper - agent vs. reference removability, size adjustment (+6.5 pp, CI [1.2, 13.8], p = 0.014), the coded sample, the monotonicity audit, the TRIM-style baseline, the extra judges, the DSL evaluation - is post hoc (Section 4.11, Conclusion validity). The abstract and Conclusion present these post hoc results with the same weight as confirmatory ones ('at equal patch size finds agent edits modestly more often removable'). The size effect sits near the significance boundary and the reference group is only 295 patches from two projects. The paper needs either a confirmatory replication on held-out data (e.g., the ~194 non-Django/SymPy Verified instances, or SWE-bench Lite/other benchmarks) or a strict reframing of these findings as hypotheses.
3. [Major - external validity] The execution study covers only Django and SymPy (295 instances), Python only, one scaffold family (mini-swe-agent bash-only), eight systems (selection criteria for these eight out of 46 are not explained), resolved patches only, and environments rebuilt for linux/arm64 rather than the official harness. The abstract and Implications generalise ('Studies that use benchmark tests to label edits as unnecessary ... should expect most such edits to encode untested behavior', p.31) far beyond this scope.
4. [Major - the 'governance' contribution is not evaluated] The title and framing promise governance of agent patches, but C5 (review/feedback loop) is proposed only, SHIFT-INTENT is evaluated only for self-consistency on contracts that a script auto-renders from benchmark test lists (Section 4.3), and the 1.5-page Section 4.8 describes three studies none of which has been carried out. The DSL itself is very small (8 productions, Listing 3), requires one goal block per test (hence 'maximum 168' goal blocks, p.17), and its value over a YAML/JSON test list is not shown. As a JSS contribution, SHIFT-INTENT and C5 currently add length, not evidence. Either evaluate them (even a small practitioner study or a field analysis of real agent PRs) or demote them to a short design section/appendix and retitle.
5. [Major - meaning of 'removable' is circular w.r.t. the benchmark] Removability is defined relative to the very FAIL_TO_PASS/PASS_TO_PASS tests that determine resolution. The paper's own coding (if validated) shows that removable mostly means 'untested', which turns RQ2 largely into a measurement of SWE-bench test adequacy rather than of patch focus. The key causal reading - 'a removable role is most often a precise pointer to a missing test' (p.29) - is never tested: no tests were written/generated for removable edits to show that they become required under a refined contract, nor was an independent oracle (UTBoost-augmented tests, PatchDiff-style differential tests, later upstream tests) used to check whether the witness loses behaviour. One coded unit even shows the witness itself is incorrect on an untested path (SQLite arity, p.21), a finding that is mentioned in one sentence and then dropped.
6. [Major - LLM-judge baseline is weak] Judges are 7B-30B open-weight models given only the issue and edit units (optionally goal tests). The claim 'no LLM judge exceeds a Matthews correlation of 0.46' (abstract) and 'LLM judges approximate the roles only partly' says little about frontier models (GPT-5-class, Claude-class) or about agentic judges that can read the repository and run tests. A trivial rule baseline (e.g., 'removable iff non-behavioural change or test/auxiliary file') and a supervised classifier are also missing. Judges are compared only on agent units; reference units are omitted.
7. [Major - monotonicity and minimality evidence is weaker than presented] (a) The 99.8% figure counts pairs, which are dominated by large patches and restricted to configurations the search chose to visit (acknowledged in 4.7 and 4.11, but not in the abstract). Patch-level, it is 97.4%, and the 'every violation is in a C patch' finding is partly by construction (Corollary 1 gives one direction; the search rarely visits configurations far from the witness). (b) The 1,602/1,603 minimum-cardinality result is dominated by trivial cases: 877 one-unit and 376 two-unit patches are minimum by construction; the informative denominator is the ~350 patches with 3-8 units and should be reported separately. (c) Exhaustive enumeration on <=8-unit patches is available and should be used to audit monotonicity on all closed configurations, removing the visitation bias. (d) Section 4.2 admits that collection/loading failures are classified as obligation failures, so a C role may reflect a missed dependency, not behavioural interference; 'certifies an interaction between edits' is therefore overstated.
8. [Major - RQ3 design partly inflates envelope gain] Probes are injected 'in a nearby module that the reference patch leaves untouched' (p.16), while the envelope selects tests by import/file-name affinity to the modules the candidate edits - which, for the probe experiment, includes the probe module. The 10 pp gain is therefore partly guaranteed by design. Probes are added to reference patches, not to agent patches; there is no equivalent-mutant analysis; and the envelope is not compared with a principled RTS (e.g., dynamic file dependencies, Gligoric et al. 2015) or generated tests. Only 19/1,346 agent patches (1.4%) show confirmed envelope regressions, so the practical value of C4 is modest.
9. [Major - length and structure] 36 pages of body text is far beyond a focused JSS research paper. The Introduction (p.2, ~20 sentences of results) restates the abstract; the RQ answers, Discussion (4.9), Implications (4.10) and Conclusion repeat the same findings almost verbatim (e.g., 'fewer than one in ten redundant', '97.4% of patches', '94% same witness' each appear 4-5 times); TRIM is discussed in at least six places (Intro, 4.7, 4.8 Study B, 4.9, 5.1, 5.3, Conclusion). Section 4.8 (planned studies, Table 11) and much of Section 3.2 (grammar, static rules, Algorithm 1) belong in an appendix or the replication package. Related work (Section 5, ~4.5 pages) comes after a 20-page evaluation and duplicates positioning already made in the Discussion.
10. [Major - revision-log writing and unfinished artefacts] The manuscript reads in places as a changelog: 'An earlier implementation matched imports across files ... That defect led to the per-module scoping rule, and the affected cases were rerun' (p.9); 'We have since aligned the implementation with the algorithm' (p.12); 'added during an earlier revision' (p.16); 'Auditing a baseline is part of the evidence' (p.31). The Data availability statement says 'This revision did not verify the public availability or completeness of that remote, and no immutable archival release has yet been made' (p.37), and lists internal file paths. For JSS this must be a verified, archived (DOI) replication package.
11. [Guideline violations] Abstract is ~380 words (JSS custom ~250). CRediT and competing-interest statements are absent (may be added at submission, but should be prepared). Affiliation is incomplete ('University of the Fraser Valley,' with no city/country). Highlights are not provided (submitted separately; fine).
12. [Consistency / numbers] (a) Intro p.2: 'another 27% affect readability alone' conflates the cosmetic mechanism (26.8%) with the 'readability only' value code (22.0%, Table 6). (b) Two pooled agent-reference differences coexist: -1.8 pp [-8.6, 6.1] in text (p.19) vs. -3.3 pp [-10.3, 5.4] in Table 5 'All agents' row, without a clear explanation of which is primary. (c) TRIM comparison: 752 same + 13 larger + 30 smaller = 795, not 797; Table 9 lists 32 'not closed' TRIM results, the text 29. (d) Section 3.5 says re-execution confirms 21 of 25 envelope regressions (19 agent + 2 reference), but Section 4.6 attributes the two reference signals to repeated-execution/caching artifacts, which contradicts them being confirmed in fresh containers. (e) Table 6 caption says Wilson intervals are in the replication package, while Section 4.1 says they 'accompany the unweighted counts'. (f) Hypotheses are named H2 and H3; H1 is never defined. (g) Detection intervals differ between text (instance-cluster [25.7, 37.3]) and Table 8 (Wilson [25.9, 37.3]) without the reader being told why two interval types are used.
13. [Positioning] Section 5 claims a 'systematic Scopus search' but reports no search strings, counts, inclusion/exclusion criteria or snowballing protocol in the paper; Table 12 is a useful start but is a family-level comparison rather than a taxonomy. Several closely related works are missing (see Questions/Missing work): logical/graph-based bytecode reduction (Kalhauge & Palsberg, PLDI 2021), untangling for review (Tao & Kim 2015; Partachi et al., Flexeme 2020; Kirinuki et al. 2014), commit-/diff-aware mutation testing (Ma et al. 2020/ Ojdanic et al.; Petrovic & Ivankovic at Google), issue-reproduction test generation on SWE-bench (SWT-bench, Mundler et al. 2024; Otter), SWE-bench test-weakness studies (SWE-Bench+, Aleithan et al. 2024), patch coverage / testing of changes (e.g., Marinescu & Cadar, KATCH), and empirical studies of agent PRs in the wild (e.g., Watanabe et al. 2025 on Claude Code PRs).
14. [Practicality] Cost is reported only as oracle-execution counts; wall time (median 38.7 s) mixes in ablations and the envelope and excludes environment construction. The 90th percentile (11 executions) hides a 256-execution maximum; for multi-module industrial patches with slow test suites, the cost claim ('small for typical patches') is not substantiated.

## 1. Readability and flow: concrete examples

Semicolons are not overused in running prose (most occur in citations and algorithms); the dominant problems are overloaded multi-clause sentences, number dumps, revision-history prose, terminology overload (witness, envelope, core obligations, refinement, withdrawal, closure, conclusive, rejection, roles N/J/C/U/X with two naming schemes) and repetition across sections. A glossary table early in Section 3 would help.

**R1. p.1 (Abstract)**  
> We prove that, when adding edits to a passing variant never breaks the contract, the reduced patch is inclusion-minimal, leave-one-out withdrawal identifies exactly the edits shared by all passing variants, and the coupled role cannot occur; every coupled edit therefore certifies an interaction between edits.

*Issue / fix:* Overloaded 50-word sentence with three undefined terms (inclusion-minimal, coupled role, leave-one-out withdrawal) and a semicolon splice. Suggest: 'We prove that the reduced patch always passes and cannot be shrunk by removing any single edit group. Under a monotonicity condition it is also inclusion-minimal, and every violation of that condition is flagged.'

**R2. p.1 (Abstract)**  
> SHIFT models the admissible patch variants as the order ideals of an edit dependency relation, returns a passing reduced patch that is withdrawal-minimal, and assigns each edit a contextual role.

*Issue / fix:* Lattice terminology is inappropriate for a JSS abstract. Suggest: 'SHIFT removes edits, together with the edits that depend on them, and re-runs the tests to find a smaller passing patch and the role of each edit.' Also cut the abstract from ~380 to ~250 words by dropping the SHIFT-INTENT sentence and secondary numbers (116,611 pairs, 1,602 of 1,603).

**R3. p.2 (Intro, para 4)**  
> A declarative language, SHIFT-INTENT, gives the contract a reviewable form with a parser, static checks, and validation against the base revision. Its usability for contract authors lies outside the present study.

*Issue / fix:* Abrupt two-sentence aside. Merge: '... validation against the base revision; we do not evaluate its usability here.' Or move the DSL out of the Introduction entirely.

**R4. p.2 (Intro, para 5)**  
> Every coupled edit therefore certifies an interaction between edits, which turns the assumption into a property that the execution records can audit.

*Issue / fix:* 'Coupled' is used before it is defined (Definition 4, p.10). Introduce the term or say 'an edit whose single removal fails although a smaller passing patch omits it'.

**R5. p.2 (Intro, para 6)**  
> Counterfactual execution of 1,379 resolved agent patches and 295 reference patches then shows that removable source edits are common in both groups: 34.1% of conclusively classified agent source edits and 35.9% of reference source edits can be omitted under the evaluated obligations. This similarity is partly a composition effect.

*Issue / fix:* This paragraph runs ~20 sentences and restates the abstract number by number. 'This similarity is partly a composition effect' is an abrupt, unexplained turn. Cut the paragraph to three or four findings and explain the composition effect in one clause ('because agents write smaller patches, and removability grows with size').

**R6. p.2 (Intro)**  
> Only about 9% are redundant or leftover from abandoned attempts, and another 27% affect readability alone.

*Issue / fix:* Numerically inconsistent with Table 6 (cosmetic mechanism 26.8% vs. 'readability only' value 22.0%). Pick one dimension and report it consistently: 'another 27% are cosmetic'.

**R7. p.4-5 (Section 2.4)**  
> The supplementary preservation tests recorded for this case show no additional regression.

*Issue / fix:* Refers to C4 before the reader knows what supplementary tests are. Delete here; the same fact is given in the C4 running example (p.12).

**R8. p.5 (Figure 1 caption)**  
> C4 also receives the contract's envelope policy η; in the retrospective study it uses the reference patch to filter test changes that the reference also causes, which a deployment would replace with explicit adjudication.

*Issue / fix:* Caption carries method detail and a semicolon splice; η is not drawn in the figure. Move the reference-filter detail to Section 3.5 and either draw η or drop it from the caption.

**R9. p.6 (Section 3.2, 'Contract refinement')**  
> The distinction matters most when the same agent proposes both the patch and the tests used to judge it. The present study evaluates patches against benchmark-defined obligations, and agent-authored contracts are outside its scope.

*Issue / fix:* Abrupt topic change inside a formal subsection. Move to Threats or Discussion.

**R10. p.9 (Section 3.3, running example)**  
> An earlier implementation matched imports across files and thereby made the unneeded import u1 appear necessary. That defect led to the per-module scoping rule, and the affected cases were rerun.

*Issue / fix:* Development history inside the method description. Delete from Section 3; if needed, mention once in Threats (internal validity).

**R11. p.10 (Section 3.4)**  
> The implementation names the four roles necessary, jointly needed, coupled, and unneeded. We keep its symbols so that the reported data remain traceable, but each role refers only to the tested configurations.

*Issue / fix:* Two naming schemes for the same four roles (N 'retained, withdrawal-sensitive' vs. 'necessary'; J 'retained alternative' vs. 'jointly needed') confuse readers throughout. Use one set of names in the paper and map to code names in the replication package.

**R12. p.12 (Section 3.5, after Proposition 2)**  
> The campaign's implementation added back only direct requirements, whereas Algorithm 3 closes the configuration transitively. We have since aligned the implementation with the algorithm. In all 25 records with a recorded envelope regression, of which re-execution confirms 21 (Section 4.6), the two configurations coincide for every omitted unit, so the recorded associations are unaffected.

*Issue / fix:* Changelog prose. Replace with one sentence in Threats: 'For all recorded envelope regressions, direct and transitive add-back coincide.'

**R13. p.13 (Section 3.7, before Theorem 2)**  
> Under the assumption, the local guarantee becomes global, and the roles acquire a precise semantic meaning. Let the core κ = ⋂{S ∈ R | Valid_K(S)} denote the set of units contained in every passing closed configuration.

*Issue / fix:* A key definition is buried in prose and renders badly (the ⋂ breaks onto a separate line in the PDF). Make it a numbered Definition with a displayed equation.

**R14. p.15 (Section 4.1, Obligations)**  
> These tests were withheld from the repair agents, but because they guide the search, they define the scope of the roles rather than validate them independently.

*Issue / fix:* Important validity point squeezed into a subordinate clause. Promote it: 'The same tests define the roles; they therefore delimit what roles mean but cannot validate them.'

**R15. p.15-16 (Section 4.1)**  
> Three further judges (Devstral 24B, GPT-OSS 20B, and Qwen3-Coder 30B) were prespecified but absent from the cluster's model caches, so we ran them after the main analysis on one seed with the same prompts and decoding.

*Issue / fix:* Infrastructure anecdote irrelevant to readers. Suggest: 'Three further judges were run with one seed after the main analysis.'

**R16. p.16 (Section 4.1, Coding)**  
> The coding was performed by an AI coder (Claude Code) following the codebook; Section 4.11 discusses this limitation.

*Issue / fix:* The single most important caveat about the headline result is buried at the end of a long paragraph after a semicolon. State it first, and in the abstract.

**R17. p.16 (Section 4.1, Statistical analysis)**  
> The protocol also allowed a comparison with SHIFT's own F1, which is vacuous because SHIFT defines the labels.

*Issue / fix:* Self-defeating sentence; delete.

**R18. p.16 (Section 4.1)**  
> The per-system comparison with reference patches, added during an earlier revision, restricts reference units to the instances that each system resolved and reports 95% intervals, Bonferroni-adjusted intervals across eight systems, and Holm-adjusted bootstrap p-values.

*Issue / fix:* 'Added during an earlier revision' is meaningless to a new reader, and three types of adjusted inference in one sentence is heavy. Replace with 'This comparison is post hoc' and move the inference detail to the Table 5 caption.

**R19. p.17 (Section 4.2)**  
> One implementation detail affects interpretation: the oracle can classify some test collection or loading failures as obligation failures, so a rejection may reflect a structural dependency as well as tested behavior.

*Issue / fix:* A validity issue that undermines the 'certifies interference' claim is hidden in Implementation. Move to Threats and quantify it.

**R20. p.18 (Section 4.4)**  
> Recent studies report that agent patches are substantially larger than developer patches (Mathai et al., 2026; Luo et al., 2026); Luo et al. (2026), for example, find about 122% more total changes for the median approach on SWE-bench Verified.

*Issue / fix:* Semicolon splice and duplicate citation. Suggest: 'Luo et al. (2026) report about 122% more total changes for the median approach on SWE-bench Verified, and Mathai et al. (2026) report a similar excess.'

**R21. p.18 (Section 4.4)**  
> Both findings are therefore correct for their constructs.

*Issue / fix:* Vague. Suggest: 'The two results measure different things: aggregate volume versus the typical paired patch.'

**R22. p.20-21 (Section 4.5, 'What removable edits look like')**  
> They also more often resemble an edit that the witness retains: 28.8% have a textual similarity of at least 0.6 to a retained unit, against 18.8% of retained units, and 69.4% lie in a file that also contains a retained unit.

*Issue / fix:* This paragraph contains 12 percentages in 9 sentences; the reader cannot keep track. Put the rule-based profile in a small table (agent/reference x removable/retained) and keep one sentence of interpretation.

**R23. p.21 (Section 4.5)**  
> Weighted by value, 35.7% of removable units have no behavioral value (13.7% none and 22.0% readability only), 33.5% have plausible behavioral value, and 29.2% implement a case that the issue text itself requests.

*Issue / fix:* 'Weighted by value' is ambiguous (the weights are post-stratification weights, not values). Say 'Post-stratified, ...' and let Table 6/Figure 6 carry the numbers.

**R24. p.21 (Section 4.5)**  
> In one coded unit the witness even depends on the omitted edit for correctness on an untested path, because a retained edit changes the arity of a registered SQLite function whose implementation the omitted edit updates.

*Issue / fix:* A finding that the witness can be semantically broken is mentioned as an aside and dropped. Either develop it (how often? detectable?) or move it to Threats as a concrete risk of adopting witnesses.

**R25. p.23 (Section 4.5, Cheaper signals)**  
> None reaches Mistral Small on the same single seed, where Mistral Small attains an F1 of 0.50 and an MCC of 0.46. ... The H3 decision is unchanged, because the best judge F1 remains Mistral Small's 0.44.

*Issue / fix:* Two different Mistral Small numbers in consecutive sentences confuse readers. Report single-seed and three-seed numbers in Table 7 side by side and refer to the table.

**R26. p.24 (Section 4.6)**  
> These numbers need careful interpretation in both directions.

*Issue / fix:* Filler sentence; delete and start with the substantive caveat.

**R27. p.26 (Section 4.7, Reduction strategies)**  
> In the other 29 the TRIM-style witness keeps a unit without a unit that SHIFT's relation says it requires. In 3 of these 29, pyflakes reports a new undefined name, so the passing witness hides a latent failure on an untested path. In the remaining 26, the relation is conservative. Inspection reveals two causes: ...

*Issue / fix:* Long cascade of nested counts (30 -> 1 + 29 -> 3 + 26) that is hard to follow and does not reconcile with Table 9 (32 not closed). Replace with a small breakdown table.

**R28. p.29 (Section 4.9)**  
> The deeper problem is an evidence mismatch. Our starting intuition was that agents analyze and repair software differently from human developers.

*Issue / fix:* Narrative of the author's journey; JSS discussion should open with the main implication. Suggest: 'Neither the location of a reference repair nor a passing whole patch establishes what each edit contributes.'

**R29. p.29 (Section 4.9)**  
> And a reviewer facing a large patch, from either source, should expect a substantial fraction of removable edits and benefit most from the witness.

*Issue / fix:* Sentence starting with 'And'; 'benefit most' is unsupported (no review study). Suggest: 'Large patches, from either source, are where removable edits concentrate.'

**R30. p.31 (Section 4.9)**  
> Auditing a baseline is part of the evidence. The exhaustive-search defect shows how a reduction comparison can fail silently once a dependency closure is involved.

*Issue / fix:* A whole Discussion subsection about the authors' own baseline bug. Compress to one sentence in Threats or a footnote; the general lesson (enumerate closed sets, not generators) can be one sentence in RQ4.

**R31. p.36 (Conclusion)**  
> Most of these edits are not residue: a blinded coding sample finds fewer than one in ten redundant or leftover and most of them carrying behavioral value that the tests leave unchecked, so a removable role is best read as a pointer to a missing obligation.

*Issue / fix:* Ungrammatical ('finds ... and most of them carrying'), and presents an unverified AI-coded result as established. Suggest: 'In a sample coded by an AI coder and pending human verification, fewer than one in ten removable edits were redundant or leftover; most appeared to implement untested behaviour.'

**R32. p.36 (Conclusion)**  
> The next steps are human verification of the coded sample with an inter-rater agreement study, a function-scoped dependency relation, a leave-one-out-first analysis, a user evaluation of the contract language and review workflow, a comparison with the original trajectory-based TRIM, and evaluation with independent preservation checks and successive development tasks.

*Issue / fix:* Six-item list in one sentence; several items (human verification, function-scoped relation) are things that should be done before submission, not future work.

**R33. p.37 (Data availability)**  
> This revision did not verify the public availability or completeness of that remote, and no immutable archival release has yet been made.

*Issue / fix:* Unacceptable in a submitted manuscript. Archive the package (Zenodo/Software Heritage DOI), verify it, and replace internal file paths with a short description and the DOI.

## 2. Length and structure

- Body is ~36 pages (references to p.40). For JSS a focused version of ~25-28 pages is realistic.
- Move to appendix / replication package: SHIFT-INTENT grammar, static rules, Algorithm 1 and the C1 running example (p.6-8); Algorithm 3 details and Proposition 2 proof (p.11-12); Section 4.3 seeded-error validation; Section 4.8 planned studies and Table 11 (reduce to a 5-line Future Work paragraph); the rule-based profile of removable edits (p.20-21); the extra-judge details; the exhaustive-baseline defect narrative.
- Repetition: Intro para 6 (p.2) = Abstract = RQ answers = Discussion 4.9 = Implications 4.10 = Conclusion. The same numbers recur 4-6 times (e.g., 9% redundant, 97.4%, 94% same witness, 1,602/1,603, 797 of 1,093). Keep numbers in the RQ sections; in Intro, Discussion and Conclusion speak in qualitative terms.
- TRIM is discussed in Intro, Section 2.1, 4.7, 4.8 (Study B), 4.9 ('Relation to trajectory-based minimization'), 5.1 and Conclusion. Consolidate into Related work plus the RQ4 result.
- Discussion 4.9 and Related work 5 overlap (both position against TRIM, untangling, test adequacy). Consider moving Related work to Section 3 position (after Background) so that the Discussion can focus on implications, and drop the per-family 'what SHIFT shares/differs' paragraphs that repeat Table 12.
- Section 4.10 Implications largely restates 4.9; merge the two into one shorter Discussion with practitioner and researcher implications.
- Section 4.11 'Research status and reproducibility' and Declaration on AI contain revision history; trim.
- Paper tries to be three papers (theory of edit contribution, DSL/tool, large empirical study of agent vs. human patches). Pick a primary contribution; the empirical study with the counterfactual method is the strongest; the DSL and C5 should be secondary.

## 3. Missing experiments and analyses (prioritised)

1. P1 (blocking): Human validation of the removable-edit coding: two independent human coders (author + external), agreement statistic (Krippendorff's alpha / Cohen's kappa) per dimension, adjudication protocol, and report AI-vs-human agreement. Increase sample to >= 300 with a better-powered reference stratum (currently n = 52).
2. P2 (blocking): Test the 'removable = missing test' claim directly. For a sample of removable edits coded as behavioural/issue-required, write or generate tests (LLM test generation, SWT-bench-style issue tests, or UTBoost-augmented tests) and show that under the refined contract the edit becomes required (Proposition 1 in action). Report the fraction of removable edits that become required.
3. P3 (blocking): Independent oracle for witness safety: run full patch vs. witness on held-out tests (UTBoost, PatchDiff-style differential tests against the reference, or upstream tests from the next release) and report how often adopting the witness loses behaviour. Quantify how often witnesses are semantically broken (the SQLite arity case).
4. P4 (high): Confirmatory replication of the post hoc findings (size-adjusted agent-reference difference, removability distribution, monotonicity rate) on held-out data: the remaining SWE-bench Verified repositories (astropy, scikit-learn, matplotlib, sphinx, pytest, requests, xarray, pylint ...), with a pre-registered analysis plan; ideally a second scaffold family (e.g., OpenHands/SWE-agent full scaffolds).
5. P5 (high): Stronger and broader judge baselines: at least one frontier model, an agentic judge with repository and test-execution access, a trivial rule baseline (non-behavioural/test/auxiliary => removable), and a supervised classifier with cross-validation; evaluate on reference units too.
6. P6 (high): Exhaustive monotonicity audit on all closed configurations of the <= 8-unit patches (removes visitation bias), report minimum-cardinality agreement separately for patches with >= 3 units, and separate structural (collection/import) from behavioural rejections in C patches.
7. P7 (medium): Dependency relation accuracy: precision/recall of the requires relation against a manual or type-checker-based ground truth on a sample; implement the function-scoped relation the paper already proposes and report how witnesses/roles change (this is cheap given recorded outcomes and should be done before submission rather than left as future work).
8. P8 (medium): RQ3 redesign: place probes outside the modules the envelope is anchored on (or report the gain stratified by whether the envelope includes tests of the probe module), inject probes into agent patches as well, compare against a principled RTS and generated tests, and estimate equivalent mutants on a sample.
9. P9 (medium): Granularity sensitivity: hunk-run units vs. AST statement units vs. function-level units; role stability across granularities.
10. P10 (medium): Flakiness/role stability: re-run full role assignment k = 3-5 times on a stratified sample of multi-unit patches to estimate role-level (not configuration-level) stability.
11. P11 (desirable, for the governance claim): A small practitioner study (e.g., 10-20 developers, within-subject: plain diff vs. SHIFT report) or a field analysis of real agent PRs (e.g., the AIDev dataset) checking whether edits SHIFT marks removable are the ones maintainers request to remove or later revert.
12. P12 (desirable): Comparison with the original TRIM using trajectories for the systems where full SWE-agent/OpenHands trajectories are public; a leave-one-out-first strategy (the paper's own Theorem 3(iv) hypothesis) evaluated on recorded data, which costs no new executions.
13. P13 (desirable): Replace the RQ1 'count of significant systems' criterion with a multilevel model giving a population-level effect with an interval; restrict footprint analyses to resolved patches (or stratify) so failed repairs are not compared with correct fixes.

**Post hoc / power assessment.** Post hoc / underpowered: agent-reference removability comparison (8 systems, as few as 28 patches for Qwen2.5-Coder and 77 for GPT-4o), size standardization and GEE (+6.5 pp, lower CI 1.2, p = 0.014), the 152-unit coding (52 reference units; subgroup intervals wide), the monotonicity audit, the TRIM-style baseline, the additional judges (one seed) and the DSL evaluation are all post hoc. Both confirmatory hypotheses (H2, H3) failed. The RQ3 envelope finding rests on 19 confirmed agent regressions. None of these are fatal individually, but together they mean the paper's positive narrative is exploratory and should be presented as such or confirmed on new data.

## 4. Positioning and related work

- The Related-work section is broad (seven families, ~80 references) and Table 12 is helpful, but it is not systematic in the JSS sense: the 'systematic Scopus search' is not reported (strings, dates, hit counts, inclusion/exclusion, snowballing, number of included studies). Either report it properly (an appendix with a PRISMA-style flow) or call it a targeted review.
- A lightweight taxonomy would strengthen positioning: dimensions such as unit of analysis (token/hunk/edit group/commit/patch), evidence (static, dynamic, test, trajectory, LLM), output (smaller patch, partition, verdict, roles), guarantee (none, 1-minimal, closure-respecting, role semantics), and whether a reference patch is required. Placing ~25 closest works in such a matrix would make the novelty claim (contract + roles + interference certificates) verifiable.
- Missing closest work: Kalhauge & Palsberg, 'Logical bytecode reduction' (PLDI 2021) - reduction over dependency-closed sets with logical constraints, directly relevant to Lemma 1/closure-aware ddmin; Tao & Kim, 'Partitioning composite code changes to facilitate code review' (MSR 2015); Partachi et al., Flexeme (ESEC/FSE 2020); Kirinuki et al. on tangled-change detection (2014); commit-aware / diff-based mutation testing (Ma et al. ICSME 2020; Ojdanic et al.; Petrovic & Ivankovic 'State of mutation testing at Google', ICSE-SEIP 2018) - directly relevant to RQ3 and to 'removable = test gap'; issue-reproduction test generation on SWE-bench (SWT-bench, Mundler et al., NeurIPS 2024; Otter, Ahmed et al. 2025); SWE-Bench+ (Aleithan et al. 2024) on weak tests and solution leakage; patch testing/coverage of changes (Marinescu & Cadar, KATCH, ESEC/FSE 2013; Covrig); empirical studies of agent PRs in the wild (e.g., Watanabe et al. 2025 on agentic PRs) and of reviewers' handling of AI-generated code. Also consider Shapley/attribution-style edit attribution and the feature-interaction literature for the interference notion.
- The novelty over Hashimoto et al. 2018, C2D2 (Song et al. 2024), DEPTEST (Yang et al. 2021) and Kalhauge & Palsberg 2019 is mainly the role semantics and the contract framing; the core reduction is a known closure-aware ddmin. The paper should state this more modestly and explain what the roles enable in practice that a reduced patch plus leave-one-out results do not.

## 5. Overstated or unsupported claims

- Abstract: 'These results argue for judging patches by contract-relative execution evidence rather than by location, size, or authorship.' - No evidence that such judgments are better (no user study, no downstream outcome), and the paper's own coding shows removable edits are mostly valuable, i.e., contract-relative evidence alone would mislead.
- Abstract/Intro/Conclusion: 'A blinded coding of 152 removable edits shows that removability rarely means redundancy...' - AI-coded, unverified by any human (Declaration p.37); must be qualified everywhere it appears.
- Discussion p.29: 'A removable role is therefore most often a precise pointer to a missing test' - 'precise' is not demonstrated; no tests were written to confirm.
- Abstract/Corollary 1: 'every coupled edit therefore certifies an interaction between edits' - holds only for a deterministic oracle and behavioural rejections; Section 4.2 admits structural collection failures are counted as obligation failures, and flakiness exists (2 of 3,746).
- Abstract: 'The monotonicity condition holds for 99.8% of 116,611 comparable executed variant pairs' - pairs are biased toward the configurations visited by the search; patch-level rate (97.4%) and the visitation caveat belong in the abstract.
- Abstract: 'the reduced patches attain minimum cardinality in 1,602 of 1,603 exhaustively checked cases' - dominated by trivially minimal one- and two-unit patches (1,253 of 1,603).
- Abstract: 'Agent patches are not systematically broader than human repairs' - failing a 31-of-46 significance-count criterion is not evidence of no difference; and the scope (one scaffold family) is omitted.
- Abstract: 'no LLM judge exceeds a Matthews correlation of 0.46' - true only for 7-30B open-weight models; does not support general statements about LLM judges.
- Title/Intro: 'Governing agent-generated patches' - governance workflow (C5) is proposed only; SHIFT-INTENT contracts were auto-generated from test lists.
- Contribution 1: 'SHIFT-INTENT makes the contracts explicit, statically checked, and executable' - true but trivially so for auto-rendered test lists; no evidence of value to authors.
- Implications p.31: 'Studies that use benchmark tests to label edits as unnecessary ... should expect most such edits to encode untested behavior rather than noise' - generalisation from 152 AI-coded units in two Python projects.
- Discussion p.30: 'RQ4 shows that the cost is small for typical patches' - wall time not cleanly measured; excludes environment construction; typical = 1-2 units.
- RQ3 answer: envelope 'statistically clear' gain - partly by design given probe placement relative to the envelope's selection anchor.

## Questions for the authors

1. Will the coded sample be re-coded by two humans (including the author) with an agreement statistic before resubmission? If the human codes disagree materially with the AI codes, which conclusions survive?
2. How were the eight systems for the execution study selected from the 46 RQ1 systems? Were they chosen before any execution data were seen?
3. Where is the protocol that fixed H2/H3 and the 31-of-46 criterion registered (timestamp, URL)? What was H1?
4. Why a 'count of significant systems >= 31' criterion rather than a single multilevel model (e.g., mixed-effects ordinal/GLMM with system and instance random effects) that estimates the population-level agent-reference difference with an interval? Does RQ1 include unresolved agent patches, and if so, why is comparing failed repairs with reference fixes meaningful for 'footprint'?
5. For the 1,603 exhaustive checks, how many patches have >= 3 units, and what is the minimum-cardinality rate on that subset? Were all closed configurations of these patches executed? If so, please audit monotonicity exhaustively on them.
6. How many C roles disappear if collection/import failures (structural rejections) are separated from behavioural failures (Section 4.2)? What fraction of rejections in C patches are structural?
7. In the probe study, what fraction of envelopes contain tests of the probe module by construction? What is the gain when the envelope is restricted to modules the probe does not touch?
8. What happens to the witness on independent tests (UTBoost, PatchDiff differential tests, or the upstream tests of the next Django/SymPy release)? How often would adopting the witness instead of the full patch lose behaviour?
9. In the SQLite arity case (p.21), the witness is incorrect on an untested path. How many other witnesses are semantically broken in this way? Could pyflakes/type checking or a call-graph check flag these automatically?
10. Why must each goal test occupy its own goal block in SHIFT-INTENT (leading to 168 blocks)? What does the DSL offer over a YAML file with the same fields, beyond static checks that a schema validator also provides?
11. Given that removable edits mostly encode untested behaviour, what is the intended maintainer action in practice: add tests (who writes them?), delete the edit, or accept the full patch? Is there any evidence that the report helps?
12. Why were frontier (closed or large open) models not included as judges, and why were judges not given repository access or the ability to execute tests?
13. How robust are roles to unit granularity (hunk-run units vs. statement- or function-level units)?
14. TRIM comparison: please reconcile 752 + 13 + 30 = 795 with 797, and 29 vs. 32 unclosed TRIM witnesses.

## Limitations (incl. societal impact)

- Removability is relative to benchmark tests that are known to be weak; conclusions about 'unnecessary' edits cannot be separated from test adequacy without an independent oracle.
- Python-only, two projects, one scaffold family, resolved patches only, arm64-rebuilt environments.
- Headline qualitative finding depends on unverified AI coding.
- The review/feedback workflow and the DSL have no user evaluation.
- Potential negative impact: if adopted as an automatic minimizer (which the author argues against), SHIFT could delete edits that implement issue-required but untested behaviour (29% of removable edits by the paper's own coding), silently degrading software; the 'review aid, not merge policy' warning should be prominent in any tool release.
- Heavy reliance on generative AI for formal results, coding, analysis and writing raises accountability questions; the author should verify all AI-produced artefacts before submission.
