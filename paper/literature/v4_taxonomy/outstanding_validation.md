# Outstanding-validation protocols

These studies have **not** been run. They are the executable plans for the requirements marked "unsupported by
current evidence" in `data/requirements.csv`. Thresholds below are proposed now, before any of these data exist; they
are not preregistered and must be registered externally before execution.

## OV1 Deployment-oracle study (R10, R6)

* **Claim tested.** Witnesses found with a contract available at review time preserve behaviour checked by an
  independent evaluation oracle.
* **Population.** A frozen set of resolved agent patches on tasks outside the 295 analysed instances (for example
  SWE-bench Verified instances from other repositories), frozen before any tuning.
* **Search contract.** Authored before analysis from information a reviewer has: the issue, the agent's own tests,
  and the repository's existing tests (as in TRIM and DRA's pruning experiment). The benchmark's hidden tests are
  not visible to SHIFT.
* **Evaluation oracle.** The hidden benchmark tests plus independently generated differential tests (PatchDiff- or
  UTBoost-style) run on full patch, witness, and reference patch.
* **Comparators.** Unchanged patch; DRA-style single reverts with the same contract; TRIM-style search; SHIFT; SHIFT
  with leave-one-out first. Same contract, same budget in executions, same environments.
* **Outcomes.** Primary: share of witnesses that fail the evaluation oracle although the full patch passes it
  (lost behaviour). Secondary: units removed, precision and recall of removals against the evaluation oracle,
  executions, unknown outcomes.
* **Analysis.** Instance-cluster bootstrap; paired comparisons on the same patches; Holm adjustment across
  comparators.
* **Success / falsification.** SHIFT loses behaviour in no more witnesses than the single-revert comparator, and in
  at most 10% of witnesses (proposed threshold). Loss above that level refutes the deployment claim.

## OV2 Human validation of edit-level judgements (R11, R7)

* **Sample.** Stratified sample of 200 units: removable source units (by mechanism stratum of the AI coding),
  retained units, and units with unknown verdicts, from agent and reference patches; seed fixed in advance.
* **Coders.** Two software developers not involved in SHIFT, blinded to authorship, role, and AI codes; codebook
  `docs/protocol/manual-coding-codebook.md`; disagreements adjudicated by a third person.
* **Outcomes.** Cohen's kappa with bootstrap interval for mechanism and for value beyond the tests; agreement of the
  human consensus with each AI coder; share of removable units that humans would delete.
* **Success / falsification.** The headline reading (removable rarely means redundant) is supported if the human
  consensus share of redundant-or-leftover removable units is below 20% with its upper 95% limit below 30%
  (proposed); it is refuted if humans would delete the majority of removable units.

## OV3 Review usefulness of the evidence report (R12)

* **Prerequisite.** Implement C5 (report generator) from the stored records; freeze its format.
* **Design.** Blinded crossover: each reviewer judges patches with the plain diff and with the SHIFT report, on
  matched tasks; order counterbalanced.
* **Primary outcome.** Correct accept/request-change decisions against an adjudicated requirement set.
* **Secondary.** Review time, confidence calibration, edits kept for documented reasons.
* **Success / falsification.** A minimum practically useful improvement of 10 percentage points in correct decisions
  (proposed); no improvement, or more confident wrong decisions, refutes the usefulness claim.

## OV4 Function-scoped dependency relation (R1 residual)

* **Change.** Scope assignments to function-local names and method definitions to their class, instead of the module.
* **Validation.** Property-based tests against brute-force closure on synthetic patches; re-run triage on the 26
  over-approximated patches and all multi-unit patches with recorded outcomes; report changed witnesses, new
  undefined-name findings (pyflakes), and execution counts. Accept only if no witness becomes unclosed under the
  module relation without a pyflakes-clean result.
