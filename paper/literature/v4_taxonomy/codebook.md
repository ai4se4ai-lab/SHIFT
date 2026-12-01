# Codebook: faceted taxonomy of edit-contribution and patch-assessment studies

## Purpose, users, object, unit

* **Purpose.** Locate SHIFT among approaches that judge code changes, expose which properties of edit-level
  judgements are established, and derive scoped design requirements. The taxonomy is not a ranking.
* **Users.** Researchers who evaluate repair or coding-agent output, tool builders, and reviewers of agent patches.
* **Object of classification.** A primary study (one or more reports, see `data/version_links.csv`).
* **Unit of analysis.** The study's main technique or main empirical analysis; secondary analyses are coded only
  when the study presents them as a contribution.
* **Organising principle.** Faceted classification. A study takes one or more categories in each facet
  (multi-label); categories within a facet are mutually distinguishable but not exclusive across studies. The tree
  in the manuscript shows facets and categories, not an exclusive partition of studies.

Why facets replace the historical families F1-F8: F1-F8 were assigned by a priority rule that mixed the *subject*
(agent or LLM patches) with the *method family* (theme), so a dependency-aware reduction study of agent patches would
have been forced into F1 and hidden from F4. The facet structure follows the multi-dimensional organisation used in
the TSE exemplar (Zhang et al., properties x components x workflow) and the majority practice (faceted analysis or
hierarchy) reported by Usman et al. (abstract level).

## Facets and categories

Facets distinguish **what decision is supported**, **what is analysed**, **how evidence is obtained**, **what
counts as correct**, **what is produced**, and **what is guaranteed**. Method families appear only in the first
facet; capabilities, assumptions, outputs, and evaluation practices are separate facets.

| Facet | Categories (code values in `generated/coding_matrix.csv`) | Decision rule |
|---|---|---|
| D Decision supported | Change reduction and isolation; Decomposition by concern; Functional history slicing; Impact estimation and fault attribution; Whole-patch correctness assessment; Test and oracle strengthening; Concise patch generation or refinement; Characterization of generated patches; Review support and governance of edits | the question the study's main output answers; multi-label when the study answers several (19 studies) |
| S Subject | Human patches; APR-tool patches; LLM patches; Coding-agent patches | who produced the changes analysed |
| G Granularity | Trajectory; Commit or changeset; Whole patch; File or method; Hunk or block; Change element or AST node; Line or statement | the smallest unit to which the study assigns a judgement or measurement |
| M Mechanism | Static dependency analysis; Dynamic dependency or coverage; Counterfactual execution; Whole-variant test execution; Similarity or metrics; Learned model; LLM judgment; Human annotation; Formal reasoning | evidence used to reach the judgement |
| O Oracle | Project tests; Generated or augmented tests; Reference patch; Human labels; Specification or contract; No oracle | what defines a correct or relevant outcome |
| O' Goal/preservation separation | present; partial; absent (verified); absent (historical full-text extraction); not reported | whether the decision distinguishes what must be achieved from what must be preserved |
| T Dependency treatment | present; partial; absent (verified); absent (historical full-text extraction); not reported | whether admissible variants or groupings respect dependencies between parts |
| X Output | Patch verdict; Measurement; Partition; Slice; Reduced change; Per-part label; Affected set; Ranking; Refined patch | the artefact delivered to the user |
| Q Guarantee | 1-minimality; Minimality under an assumption; Soundness or safety; none stated; not reported; suffix "[abstract-level, unverified]" | a property the authors state for the output, with its assumption |
| E Evidence tier | FT-verified; historical-full-text; abstract-only | how the coding was obtained (AM8) |

### Operational rules, examples, and counterexamples

* **M1 Counterfactual execution** = executing variants in which parts of the analysed change are withdrawn or
  reverted. Example: DRA reverts each block and reruns the task tests. Counterexample: SWE-ABS executes *mutants* of
  a patch to generate tests; this is whole-variant test execution, not withdrawal (rule added after the second pass).
* **M2 Whole-variant test execution** = the patch, or a candidate, is executed as a whole.
* **T1 Dependency present** = an explicit relation or graph determines which parts must stay together (C2D2's
  dependency-sensitive DD, CSlicer's dependency analysis). **Partial** = a proxy such as trajectory order (TRIM),
  agent-judged ordering (RucTangle), or refactoring separation (BugBuilder). **Absent (verified)** = the full text
  shows that parts are removed without dependency handling (DRA counts unappliable or unparsable reverts as needed).
* **O'1 Separation present** = distinct obligations for the fix and for preserved behaviour, or held-out tests that
  play the preservation role. Boundary Contracts' required/protected artefact roles are coded partial.
* **X1 Per-part label** = each part receives an individual judgement (needed/unneeded, critical/non-critical,
  bug-fix/refactoring). Unlabelled grouping is a partition, not a per-part label.
* **Q1** A guarantee is coded only when stated by the authors. A definitional link (DRA's "NP = 1 iff 1-minimal") is
  not an algorithmic guarantee.

### Missing-data rules

The historical extraction uses `no` both for "the paper shows it is absent" and "not mentioned". This revision
keeps that ambiguity visible: `no` from an abstract-only row becomes *not reported*; `no` from a row that A marked as
full-text becomes *absent (historical full-text extraction)*; only full-text verification produces *absent
(verified)*. Missing information is never converted into a negative capability in a novelty claim.

## Capability states for nearest competitors (`data/verification.csv`)

States: **P** present; **C** partial or conditional; **A** explicitly absent; **NR** not reported in the inspected
sections; **I** full text inaccessible; **NA** not applicable. Capabilities: K1 sub-patch unit; K2 counterfactual
execution; K3 joint withdrawal search; K4 dependency-aware variants; K5 goal/preservation separation; K6 search
oracle separate from evaluation oracle; K7 per-unit role or label; K8 stated guarantee; K9 preservation evidence
beyond the decision oracle; K10 reference patches assessed with the same method; K11 agent or LLM patches; K12
explicit task contract; K13 human validation of labels.

## Revisions and validation

| Rev | Change | Trigger |
|---|---|---|
| CB1 | Facets replace F1-F8 | priority rule hid multi-membership |
| CB2 | Missing-data states | abstract-only extraction |
| CB3 | Rule M1 (mutants are not withdrawal) | second-pass disagreement on SWE-ABS |
| CB4 | Abstract-level qualifier on guarantees | 8 of 10 stated guarantees come from abstracts |

Validation performed (`generated/summary.json`):
* **Classifiability.** Every one of the 182 studies received at least one category in D, S, G, and M (checked).
* **Stability on new studies.** The 20 amendment studies were coded with the final categories; no new category was
  needed. Two amendment studies (delegation contracts, runtime contracts) fell under "Review support and
  governance of edits", which held two historical studies, so that category's boundary was exercised but not changed.
* **Second-pass consistency** (same AI coder family, title and abstract only, 30 studies stratified by tier and
  stream, seed 2026): decision supported 29/30; counterfactual execution 28/30 (kappa 0.63) before rule M1 and 29/30
  (kappa 0.78) after it, the revision being triggered by this very comparison; per-part output 24/30 (kappa 0.44);
  agent or LLM subject 30/30; dependency present 28/30 (kappa 0.76). The low per-part value marks the output facet
  as the least reliable; no central claim rests on it.
* **Abstract-versus-full-text correction.** Full-text verification changed six coded values in six of the 28
  FT-verified studies, and rule M1 changed one abstract-level value (`generated/verification_corrections.csv`).
  Four of the seven corrections removed a counterfactual-execution code from whole-patch test-strengthening studies.
* **Redundancy.** "Characterization of generated patches" overlaps "Whole-patch correctness assessment" for empirical
  correctness studies; both labels are kept when a study measures correctness as an empirical characterisation.

These are self-audits by AI coders (screener A, coder C). They are not independent human reliability.
