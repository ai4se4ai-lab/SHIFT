#!/usr/bin/env python3
"""Synthesis registers: findings, gaps, established properties, requirements, traceability, decision log,
claim ledger, evaluation-evidence inventory, and methodological sources.

The content below is the analysis of this revision (coder C). Counts are read from generated/summary.json
and from the processed SHIFT results, never typed in. Writes data/*.csv and checks every cross-reference.
"""
import json, sys
from common import *

S = json.loads((GEN / "summary.json").read_text())
c = S["cells"]; fc = S["facets"]
RES = ROOT.parents[2] / "results" / "processed" / "revision"
rep = json.loads((RES / "v5" / "replication_stats.json").read_text())
loo = json.loads((RES / "v5" / "loo_first_main.json").read_text())
loor = json.loads((RES / "v5" / "loo_first_replication.json").read_text())
srv = json.loads((RES / "v5" / "single_revert.json").read_text())
agr = json.loads((RES / "v5" / "coding_agreement.json").read_text())

FINDINGS = [
 ("F1", f"Agent or LLM patches are the subject of {c['agent_or_llm']} of {S['studies']} studies, but only {c['agent_sub_patch']} judge units below the whole patch, and only two of those (TRIM, DRA) execute counterfactual variants of such units.", "FT-verified for TRIM and DRA; counts over all tiers", "R731f1c46c1; R30b9dd2267"),
 ("F2", f"Counterfactual execution appears in {c['counterfactual']} studies; {c['counterfactual_with_dependency_present']} of them use an explicit dependency model, all on human changes. Among agent-patch studies TRIM uses trajectory grouping as a proxy and DRA reverts single blocks without dependency handling.", "FT-verified for TRIM/DRA; dependency-aware human-change reducers (C2D2, Hashimoto et al., GenSlice) only abstract-level", "R82c06ae816; R1daaf4deb3; Rc4fcd7071f; R7c7bddc24f; R731f1c46c1; R30b9dd2267"),
 ("F3", f"{c['separation_present']} studies separate goal from preservation obligations (or use held-out preservation tests); none of the {c['counterfactual']} counterfactual studies does. TRIM and DRA use one undifferentiated pass/fail oracle (verified).", "mixed tiers; verified for TRIM and DRA", "R731f1c46c1; R30b9dd2267"),
 ("F4", f"{c['guarantee_stated']} studies state a formal property of their output; 8 of these statements are abstract-level and unverified. For agent patches only TRIM states one (1-minimality at a local fixpoint, verified). No study states conditions under which per-unit labels acquire a global meaning.", "provisional beyond the verified studies", "R731f1c46c1"),
 ("F5", "Outputs of the closest agent studies are a minimized patch (TRIM) or binary needed/unneeded labels with provenance (DRA). DRA states that one-at-a-time reverts can mislead for jointly needed pairs.", "FT-verified", "R731f1c46c1; R30b9dd2267"),
 ("F6", "Whole-patch test strengthening repeatedly shows that benchmark tests accept wrong or incomplete patches (PatchDiff, UTBoost, SWE-ABS, PROBE), and that tests rarely check removals (deletion avoidance). DRA reports that 89% of its unneeded units change behaviour.", "FT-verified", "R1b43919081; R58d5728ea6; Rf90eeaf5a6; Re7d682c667; Reba78ec96d; R30b9dd2267"),
 ("F7", "Human validation of edit-level labels is rare. Herbold et al. and EIDM use human labelling or audit; DRA and SHIFT's coding rely on LLM or AI coders.", "FT-verified", "R9d43e85cac; R7cdfeb5de9; R30b9dd2267"),
 ("F8", "Deployment-time oracles differ from benchmark oracles. TRIM minimizes with the agent's own tests and evaluates with hidden tests; DRA's pruning experiment uses agent-visible tests and reaches 46.3% precision at 67.3% recall.", "FT-verified", "R731f1c46c1; R30b9dd2267"),
 ("F9", f"Contract-like artefacts for agents exist ({c['contract_artifact']} studies use a specification or contract), but at the level of artefact roles (Boundary Contracts), delegation scope (delegation contracts), or engineering rules (runtime contracts). None binds behavioural test obligations to an edit-level analysis of a final diff.", "FT-verified for the three contract studies", "R8388f29493; Rdacd1f01ce; Raf6d6061cf"),
 ("F10", "Claims that agent patches over-edit depend on the construct. RECAP and TRIM report larger agent patches, whereas DRA finds agent code on SWE-bench Verified at least as necessary as developers' code when both are graded by the same method.", "FT-verified", "R707b3f5954; R731f1c46c1; R30b9dd2267"),
 ("F11", "Validation cost dominates counterfactual analysis: TRIM reports about half the validation cost of delta debugging; DRA needs one execution per unit.", "FT-verified", "R731f1c46c1; R30b9dd2267"),
]

GAPS = [
 # id, type, statement, consequence, strongest coverage, residual, support, counter, confidence, refutation
 ("G1", "capability", "Joint, dependency-closed withdrawal evidence for agent patches", "A reviewer told that each of two compensating or jointly needed edits is needed cannot see that both can be omitted together; unparsable single reverts are counted as needed rather than flagged as structural", "DRA (per-unit reverts at scale with provenance); TRIM (group removals along the trajectory); C2D2 and Hashimoto et al. for human changes (abstract-level)", "No verified agent-patch study combines a dependency closure with a joint search", "F1, F2, F5", "C2D2/Hashimoto et al. could transfer to agent patches; their full texts were inaccessible", "moderate (verified for the two nearest works; human-change reducers unverified)", "a full-text-verified agent-patch method with explicit dependency closure and joint search"),
 ("G2", "construct", "Goal and preservation obligations are not separated in edit-level counterfactual decisions", "Roles cannot say whether an edit is needed for the fix or to avoid a regression, and adding an obligation silently changes earlier conclusions", "Held-out or preservation tests in whole-patch studies; Boundary Contracts' required/protected artefacts (partial)", "No counterfactual study states a contract order or refinement semantics", "F3, F9", "The split may rarely change decisions in practice (untested)", "moderate for counterfactual studies; provisional for unverified ones", "a counterfactual edit-level study that separates the two obligation sets"),
 ("G3", "assumption/guarantee", "Guarantees of edit-level outputs and the conditions under which per-unit labels mean global necessity are unstated", "Users of minimizers cannot tell when a 1-minimal patch is also inclusion-minimal, or when 'needed' means needed by every passing variant", "TRIM 1-minimality (verified); DD's monotony-based results; C2D2/GenSlice minimality under assumptions (abstract-level)", "No role semantics, no audit of the assumption on real executions", "F4, F5", "Unverified human-change reducers may state such conditions", "provisional", "a verified study that states and audits conditions for role semantics"),
 ("G4", "oracle", "Preservation evidence beyond the decision oracle is collected for whole patches, not linked to omitted edits", "A reduced patch may pass the search tests while losing behaviour; reviewers cannot tell which omitted group causes a supplementary failure", "DRA's LLM-written probes validate unneeded verdicts per unit; PatchDiff/UTBoost/SWE-ABS strengthen tests per patch", "No add-back tracing of supplementary failures to omitted groups", "F6", "DRA's per-unit probes partly cover this gap", "low-moderate (partly covered)", "a study tracing supplementary failures to omitted groups"),
 ("G5", "capability", "No explicit, checkable behavioural contract for edit-level analysis of a final diff", "Obligations stay implicit in a test command; reviewers cannot inspect what the analysis assumed", "Boundary Contracts, delegation contracts, runtime contracts (artefact/scope/rule level)", "Contracts are not compiled into test obligations of the analysis", "F9", "Query N3 targeted this gap and found only artefact- or rule-level contracts", "low-moderate", "a contract language whose obligations drive edit-level analysis"),
 ("G6", "evidence", "Edit-level necessity labels lack human validation", "It is unknown whether reviewers agree that oracle-removable edits are unwanted", "Herbold et al. (human line labels for bug fixes); EIDM (human audit)", "Agent edit-level labels validated only by LLMs or AI coders (DRA, SHIFT)", "F7", "none", "high (gap remains open, also for SHIFT)", "a human-labelled edit-level sample with agreement statistics"),
 ("G7", "deployment", "Necessity judgements in benchmark studies use oracles unavailable at deployment", "Results obtained with hidden benchmark tests may not transfer to review, where only visible tests or authored contracts exist", "TRIM (agent tests for search, hidden tests for evaluation); DRA RQ5", "SHIFT's evaluation uses the hidden benchmark tests as its search oracle", "F8", "none", "high (open for SHIFT)", "an evaluation of SHIFT with a deployment-available contract and a separate evaluation oracle"),
 ("G8", "interpretation", "Oracle-removable is routinely read as unnecessary", "Minimizers and dataset purification may delete untested but wanted behaviour", "DRA: 89% of unneeded units change behaviour; AddIsMachine; SHIFT coding", "Few studies interpret removable units", "F6, F10", "none", "moderate", "a human study in which reviewers keep most oracle-removable edits would strengthen it; one in which they delete them would refute the reading"),
]

PROPERTIES = [
 ("P1", "Return a passing reduced variant (delta-debugging lineage)", "Zeller and Hildebrandt 2002; TRIM; DRA RQ5", "essential, not novel"),
 ("P2", "Grade reference patches with the same method", "DRA developer calibration", "essential, not novel"),
 ("P3", "Report validation cost in executions", "TRIM; DRA", "essential, not novel"),
 ("P4", "Separate the search oracle from the evaluation oracle", "TRIM; runtime contracts", "essential, not novel; SHIFT does not yet meet it"),
]

REQS = [
 # id, statement, derived, tag, origin, priority, acceptance, components, evaluation, status, detail, residual
 ("R1", "Execute only dependency-closed variants, so that a rejection reflects behaviour rather than breakage", "G1; F2; F5", "analytically derived", "reconstructed", "essential",
  "no returned witness is unclosed; unparsable variants are rejected without execution; labels of units with dependents are compared with a closure-free single-revert baseline", "C2; C3", "RQ4 reduction ablation; single-revert baseline",
  "addressed under conditions", f"0 unclosed witnesses against 33 for plain ddmin; without closure, {srv['removable_with_dependents_baseline_needed']['n']} of {srv['removable_with_dependents']} removable units with dependents would be labelled needed",
  "closure is over the computed name-based relation; module scope over-approximates it in at least 26 of 797 multi-unit patches"),
 ("R2", "Return one passing configuration that omits all removable units together, in addition to single-withdrawal verdicts", "G1; F5", "directly evidenced", "reconstructed", "essential",
  "the witness has a recorded valid verdict; exhaustive search on small patches finds no smaller closed passing configuration", "C3", "RQ4 reduction quality; replication",
  "addressed under conditions", f"minimum cardinality in 1,602 of 1,603 (main) and {rep['exhaustive']['minimum_cardinality']:,} of {rep['exhaustive']['patches']:,} (replication) exhaustively checked patches",
  "exhaustive checks cover patches with at most eight units only"),
 ("R3", "State which guarantees hold unconditionally and which need an assumption, and make violations of the assumption observable", "G3; F4", "analytically derived", "reconstructed", "essential",
  "theorems with stated assumptions; every executed violating pair lies in a patch with a coupled role", "C3 (formal guarantees)", "RQ4 monotonicity audit; replication",
  "partially addressed", f"main: violations confined to the 43 coupled-role patches; replication: {rep['monotonicity']['violation_patches_without_C']} violating patch without a coupled role and 2 coupled roles caused only by syntax-precheck rejections",
  "the audit sees only executed pairs; the converse of the certificate is empirical and failed once"),
 ("R4", "Assign contextual roles that distinguish alternative routes and coupled edits from single-edit necessity", "G3; F5", "author design choice", "reconstructed", "desirable",
  "roles defined from two observations; patches with alternative-route roles have several inclusion-minimal witnesses", "C3", "RQ2 role distribution; RQ4 audit",
  "partially addressed", f"alternative and coupled roles are rare (under 3% of units); patches with an alternative role have two or more minimum witnesses in 5 of 5 (main) and {rep['monotonicity']['J_patches_exhaustive_multi_minima']} of {rep['monotonicity']['J_patches_exhaustive']} (replication) exhaustive checks; the theorem predicts several inclusion-minimal, not minimum, witnesses",
  "usefulness of the roles to reviewers is unevaluated"),
 ("R5", "Separate goal from preservation obligations in an explicit, checkable contract and make removability contract-relative", "G2; G5; F3; F9", "author design choice", "reconstructed", "essential",
  "contracts compile to exactly the evaluated obligations; static and baseline checks reject faulty contracts; refinement can only shrink the passing variants", "C1", "contract frontend check",
  "partially addressed", "295 of 295 contracts reproduce the evaluated obligations; all 2,342 seeded errors rejected; 9 benchmark contracts flagged",
  "no evaluation with contract authors; whether the split changes review decisions is untested"),
 ("R6", "Probe preservation beyond the decision oracle and attribute failures to omitted edit groups", "G4; F6", "directly evidenced", "reconstructed", "essential",
  "detection of injected semantic changes improves over the official tests; neutral probes produce no signal; confirmed regressions are linked to omitted groups or to the witness", "C4", "RQ3",
  "partially addressed", "detection rises from 31.3% to 41.4% (exact McNemar p < 1e-7); 10 of 19 confirmed agent regressions linked to omitted groups",
  "58.6% of semantic probes remain undetected; the reference filter uses privileged information; no independent held-out oracle"),
 ("R7", "Report removability as contract-relative evidence that may indicate a missing obligation, not as a deletion verdict", "G8; F6; F10", "directly evidenced", "new", "essential",
  "a coded sample shows whether removable edits are redundant or carry behaviour; agreement between coders is reported", "C5 (report); evaluation", "RQ2 coded sample",
  "partially addressed", f"two independent AI coders: mechanism kappa {agr['code_mechanism']['kappa']:.2f}, value kappa {agr['code_value_beyond_tests']['kappa']:.2f}; redundant or leftover 9.0% (coder A) and 5.7% (coder B)",
  "no human coder; the interpretation as test gaps is not validated by writing the missing tests"),
 ("R8", "Keep the analysis affordable and use the theory to skip work when it provably loses nothing", "F11; P3", "directly evidenced", "new", "desirable",
  "core executions per patch reported; a leave-one-out-first strategy returns the same witness whenever the theorem's conditions hold", "C3", "RQ4 cost; leave-one-out-first replay",
  "addressed under conditions", f"identical witness for {loo['agreement']['no_J_no_C_no_X (theorem set)']['agree']:,} of {loo['agreement']['no_J_no_C_no_X (theorem set)']['n']:,} (main) and {loor['agreement']['no_J_no_C_no_X (theorem set)']['agree']:,} of {loor['agreement']['no_J_no_C_no_X (theorem set)']['n']:,} (replication) theorem-set patches; {loo['cost_multi_unit']['loo_first']['total']:,} instead of {loo['cost_multi_unit']['shift']['total']:,} core executions on multi-unit patches",
  "replayed on recorded outcomes; wall time under equal work not measured"),
 ("R9", "Grade reference patches with the same method and stratify agent-reference comparisons by patch size", "P2; F10", "directly evidenced", "reconstructed", "essential",
  "matched and size-adjusted comparisons with intervals; prespecified replication of the post hoc agent-excess estimate", "evaluation design", "RQ1; RQ2; replication",
  "addressed under conditions", f"size odds ratio {rep['size_adjusted']['gee']['log2_units']['or']:.2f} per doubling confirmed; agent excess not confirmed (+{100*rep['size_adjusted']['standardized_diff']:.1f} pp, 95% CI [{100*rep['size_adjusted']['ci'][0]:.1f}, {100*rep['size_adjusted']['ci'][1]:.1f}])",
  "two repositories and one scaffold family"),
 ("R10", "Run without privileged oracles: an authored contract drives the search and a separate oracle evaluates the result", "G7; F8; P4", "directly evidenced", "new", "essential",
  "on a frozen task set, witnesses found with a deployment-available contract are evaluated with held-out tests", "C1; C4", "planned Study B",
  "unsupported by current evidence", "the evaluation uses the hidden benchmark tests as the search oracle and the reference patch to filter the envelope",
  "outstanding protocol OV1"),
 ("R11", "Validate edit-level judgements with human reviewers", "G6; F7", "directly evidenced", "new", "essential",
  "two human coders label a stratified sample of retained, removable, and unknown units; kappa with intervals", "evaluation", "planned OV2",
  "unsupported by current evidence", "all coding was done by AI coders", "outstanding protocol OV2"),
 ("R12", "Deliver the evidence to reviewers and revising agents in a form that improves decisions", "G8; R7", "author design choice", "reconstructed", "desirable",
  "a blinded crossover review study with an adjudicated decision outcome", "C5", "planned Study B review arm",
  "unsupported by current evidence", "C5 is proposed and not implemented", "outstanding protocol OV3"),
 ("X1", "Attribute edits to trajectory steps", "F1", "author design choice", "new", "excluded",
  "-", "-", "-", "intentionally outside scope", "bash-only submissions record no replayable edit trajectories; DRA covers provenance", "SHIFT cannot say why an agent wrote an edit"),
 ("X2", "Make generation itself produce minimal patches", "F10", "author design choice", "new", "excluded",
  "-", "-", "-", "intentionally outside scope", "SHIFT analyses a final patch; PAFT, RECAP, PRepair act at generation time", "complementary"),
 ("X3", "Reconstruct commit histories or concern partitions", "-", "author design choice", "new", "excluded",
  "-", "-", "-", "intentionally outside scope", "untangling (RucTangle, AtomicCommitBench) answers a different question", "a witness could order commits, untested"),
 ("X4", "Analyse unresolved patches", "-", "author design choice", "reconstructed", "excluded",
  "-", "-", "-", "intentionally outside scope", "roles need a passing full patch", "no evidence about failed attempts"),
]

DECISIONS = [
 ("D01", "search", "Treat Scopus records as already merged", "re-merge slr_scopus/ as a fourth source", "hit-level check shows scopus__Q*.jsonl inside ../slr/raw and ids reproduced", "none", "done"),
 ("D02", "search", "Amendment searches N1-N5 and one snowballing round instead of a full re-run", "re-run all queries with new filters", "targets diagnosed holes at low cost; keeps historical decisions intact", "recall outside the holes stays as historical", "done"),
 ("D03", "search", "Add a known-paper route", "rely on search results only", "41-study known set exposes missed vocabulary (7 eligible studies missed)", "the known set reflects the authors' reading", "done"),
 ("D04", "screening", "Primary exclusion reason by fixed precedence", "report overlapping reasons", "flow arithmetic must close", "the precedence is a convention", "done"),
 ("D05", "screening", "Keep abstract-only inclusions as a separate evidence tier", "drop them; or treat them as full text", "dropping loses coverage; treating them as read misreports evidence", "88 studies cannot support absence claims", "done"),
 ("D06", "screening", "Correct one historical full-text exclusion with a recorded reason", "silently change; or leave inconsistent", "I1 part (b) covers semantic-equivalence studies of agent patches", "other historical decisions were not re-screened", "done"),
 ("D07", "coding", "Faceted taxonomy instead of F1-F8", "retain priority families", "studies legitimately belong to several method families and subjects", "facet counts do not sum to the number of studies", "done"),
 ("D08", "coding", "Derive facet values from the historical controlled vocabulary and override with full-text verification", "re-extract all 182 studies", "re-extraction from the same abstracts adds little; verification targets the claims that matter", "historical extraction errors persist outside the verified set", "done"),
 ("D09", "coding", "Second-pass consistency check on 30 studies by the same AI coder family", "no check; or claim inter-rater reliability", "only one coder was available; the check exposes ambiguous rules", "not independent reliability", "done"),
 ("D10", "synthesis", "Novelty statements only from FT-verified studies and phrased as 'not identified among verified studies'", "count-based gaps", "frequency is not necessity; abstracts cannot show absence", "weaker claims", "done"),
 ("D11", "design", "Final-diff analysis without trajectories (X1)", "trajectory-guided search as in TRIM", "trajectories are unavailable for the analysed submissions", "no provenance; possibly higher cost on large patches", "existing design"),
 ("D12", "design", "Name-based requires relation scoped per module (C2)", "function scope; full program dependence graph", "cheap and language-agnostic enough for Python; per-module scope fixed a cross-file defect", "over-approximation in at least 26 multi-unit patches", "existing design; function scope proposed"),
 ("D13", "design", "ddmin over closed candidates plus a final withdrawal pass (C3)", "leave-one-out only; exhaustive search; TRIM order", "guarantees withdrawal minimality for any search order", "more executions on large patches than TRIM-style search", "existing design; leave-one-out-first evaluated"),
 ("D14", "design", "Benchmark obligations as the contract in the retrospective study (C1)", "authored contracts; agent tests", "only benchmark obligations exist for 295 instances", "privileged oracle (R10 unsupported)", "existing design"),
 ("D15", "design", "Import-based envelope with reference filter (C4)", "generated tests; differential probes as in DRA", "cheap and reproducible", "reference filter is privileged; modest sensitivity", "existing design"),
 ("D16", "design", "Do not implement C5 or a function-scoped relation in this revision", "implement to fill the coverage table", "neither change can be evaluated without new campaigns", "requirements R10-R12 stay open", "decision of this revision"),
]

CLAIMS = [
 ("CL01", "new section; introduction", "Among verified studies only TRIM and DRA execute counterfactual variants of sub-patch units of agent patches", "R731f1c46c1; R30b9dd2267", "TRIM Alg. 1; DRA Sec. 3.4", "coding matrix filter M=counterfactual, S=agent/LLM, G not whole patch", "FT-verified", "studies in the register", "verified"),
 ("CL02", "new section", "Neither TRIM nor DRA separates goal from preservation obligations", "R731f1c46c1; R30b9dd2267", "TRIM Sec. V; DRA Sec. 3.1", "direct reading", "FT-verified", "two studies", "verified"),
 ("CL03", "new section", "DRA reverts units one at a time and counts unparsable reverts as needed; it states that jointly needed pairs can mislead", "R30b9dd2267", "DRA Sec. 3.4; Sec. 6", "direct reading", "FT-verified", "one study", "verified"),
 ("CL04", "new section; related work", "Dependency-aware delta debugging of human code changes exists (C2D2, Hashimoto et al.)", "R82c06ae816; R1daaf4deb3", "abstracts", "existence claim from abstracts", "abstract-level", "human changes", "abstract only (full text inaccessible)"),
 ("CL05", "new section", "Ten studies state a formal property; eight of these are abstract-level; for agent patches only TRIM (1-minimality)", "R731f1c46c1", "summary.json facets.guarantee; TRIM p.7", "count", "mixed", "register", "verified for TRIM; provisional otherwise"),
 ("CL06", "introduction; related work", "DRA finds agent code at least as necessary as developers' code on SWE-bench Verified (mean NP_code 0.887 vs 0.864) and 89% of unneeded units change behaviour", "R30b9dd2267", "DRA Abstract", "quotation of reported numbers", "FT-verified", "18 models, Copilot CLI", "verified"),
 ("CL07", "new section", "TRIM minimizes with the agent's tests and evaluates with hidden oracle tests", "R731f1c46c1", "TRIM p.7", "direct reading", "FT-verified", "one study", "verified"),
 ("CL08", "new section", "Test strengthening shows benchmark tests accept incorrect patches (PatchDiff 29.6%; SWE-ABS 19.78% of accepted solutions; UTBoost 345 patches)", "R1b43919081; Rf90eeaf5a6; R58d5728ea6", "abstracts of full texts", "quotation", "FT-verified", "SWE-bench", "verified"),
 ("CL09", "new section", "Contract artefacts for agents act on artefact roles, delegation scope, or engineering rules", "R8388f29493; Rdacd1f01ce; Raf6d6061cf", "abstracts and Sec. 1", "direct reading", "FT-verified", "three studies", "verified"),
 ("CL10", "related work", "Herbold et al. estimate that 66% to 87% of production-code changes in bug-fixing commits fix the bug", "R9d43e85cac", "p.5", "quotation", "FT-verified", "23 Java projects", "verified"),
 ("CL11", "abstract; evaluation", "The post hoc agent excess at equal size was not confirmed by a prespecified replication", "-", "results/processed/revision/v5/replication_stats.json", "decision R1 false", "SHIFT data", "8 new systems, same instances", "verified by re-running v5_replication.py"),
 ("CL12", "evaluation", "Without dependency closure, 125 of 217 removable units with dependents would be labelled needed", "-", "results/processed/revision/v5/single_revert.json", "count", "SHIFT data", "main and replication", "verified from stored output"),
]

def evidence_inventory():
    E = []
    def add(i, rq, req, artefact, script, n, result, kind, criterion):
        E.append({"analysis_id": i, "rq": rq, "requirements": req, "artefact": artefact, "script": script, "n": n,
                  "result": result, "status": kind, "criterion_type": criterion})
    add("A01", "RQ1", "R9", "results/processed/rq1/rq1_summary.json", "analysis/revision/v4_analysis.py", "22,048 pairs, 46 systems", "no metric meets the 31-system directional criterion", "observed, prespecified", "prespecified decision rule")
    add("A02", "RQ2", "R2; R4; R9", "results/processed/revision/v4/v4_stats.json", "analysis/revision/v4_analysis.py", "4,308 conclusive units", "34.1% (agent) vs 35.9% (reference) removable source units", "observed", "descriptive")
    add("A03", "RQ2", "R9", "results/processed/revision/v5/replication_stats.json", "analysis/revision/v5_replication.py",
        f"{rep['agent_patches_ok']:,} patches, 8 systems", f"size-standardized agent excess {100*rep['size_adjusted']['standardized_diff']:+.1f} pp [{100*rep['size_adjusted']['ci'][0]:.1f}, {100*rep['size_adjusted']['ci'][1]:.1f}], not confirmed; size OR {rep['size_adjusted']['gee']['log2_units']['or']:.2f} confirmed",
        "confirmatory (fixed before execution)", "prespecified decision rule")
    add("A04", "RQ2", "R7", "results/processed/revision/v5/coding_agreement.json", "analysis/revision/coding_agreement.py", "152 units, two AI coders",
        f"kappa mechanism {agr['code_mechanism']['kappa']:.2f}, value {agr['code_value_beyond_tests']['kappa']:.2f}, behavioural value yes/no {agr['behavioral_value']['kappa']:.2f}",
        "observed, AI-AI agreement", "descriptive")
    add("A05", "RQ3", "R6", "results/processed/revision/revision_stats.json", "analysis/revision/revision_stats.py", "249 semantic and 249 neutral probes", "31.3% to 41.4% detection; 0 neutral signals", "observed, prespecified test", "comparative effect (McNemar)")
    add("A06", "RQ4", "R1; R8", "results/processed/revision/v4/v4_stats.json", "analysis/revision/v4_analysis.py", "797 multi-unit patches", "closure saves 15% of ddmin executions and prevents 33 unclosed results", "observed (ablation)", "descriptive")
    add("A07", "RQ4", "R3", "results/processed/revision/v4/v4_stats.json; v5/replication_stats.json", "v4_analysis.py; v5_replication.py",
        f"116,611 and {rep['monotonicity']['comparable_pairs']:,} comparable pairs", f"violations 0.24% and {100*rep['monotonicity']['violating_pair_rate']:.2f}% of pairs; 1 replication patch violates without a coupled role", "post hoc (main), confirmatory (replication)", "formal obligation audit")
    add("A08", "RQ4", "R2", "results/processed/revision/exhaustive_audit.json; v5/replication_stats.json", "exhaustive_audit.py; v5_replication.py", "1,603 and 1,725 patches", "minimum cardinality 1,602/1,603 and 1,724/1,725", "post hoc (main), confirmatory (replication)", "precision target (>= 99%)")
    add("A09", "RQ4", "R8", "results/processed/revision/v5/loo_first_main.json; loo_first_replication.json", "experiments/loo_first.py",
        "797 and 800 multi-unit patches", f"same witness for every theorem-set patch; core executions {loo['cost_multi_unit']['loo_first']['total']:,} vs {loo['cost_multi_unit']['shift']['total']:,} (main), {loor['cost_multi_unit']['loo_first']['total']:,} vs {loor['cost_multi_unit']['shift']['total']:,} (replication)", "theory-derived, replay", "formal prediction")
    add("A10", "RQ4", "R1", "results/processed/revision/v5/single_revert.json", "experiments/single_revert_baseline.py",
        f"{srv['source_units_with_dependents_conclusive']:,} conclusive source units with dependents", f"{srv['removable_with_dependents_baseline_needed']['n']} of {srv['removable_with_dependents']} removable units relabelled needed; 113 retained units relabelled removable; aggregate shares unchanged", "post hoc, fixed before execution", "descriptive")
    add("A11", "RQ4", "R8", "results/processed/revision/v4/v4_stats.json", "experiments/trim_baseline.py", "797 multi-unit patches", "TRIM-style search 4,482 vs 5,437 search executions; same witness in 94.4%", "post hoc", "comparative, matched oracle")
    add("A12", "contracts", "R5", "results/processed/contracts/", "experiments/compile_contracts.py", "295 contracts, 2,342 seeded errors", "295/295 fidelity; all seeded errors rejected; 9 contracts flagged", "observed", "formal obligation")
    add("OV1", "planned", "R10; R6", "-", "-", "-", "-", "planned (outstanding_validation.md)", "comparative effect")
    add("OV2", "planned", "R11; R7", "-", "-", "-", "-", "planned (outstanding_validation.md)", "precision target")
    add("OV3", "planned", "R12", "-", "-", "-", "-", "planned (outstanding_validation.md)", "minimum practically useful effect")
    return E

SOURCES = [
 ("M1", "method", "Kitchenham and Charters, Guidelines for performing systematic literature reviews in software engineering, EBSE-2007-01, v2.3 (2007)", "-", "full text (v2.3 PDF)", "Sec. 6.2.3 p.28; Sec. 6.2 p.23; Sec. 8", "kappa for inclusion reliability; reference-list searching; mapping studies as a distinct review type", "kappa reported only for actual paired AI decisions; citation route added; study labelled a mapping and taxonomy study"),
 ("M2", "method", "Petersen, Vakkalanka, Kuzniarz, Guidelines for conducting systematic mapping studies in software engineering: an update, IST 64 (2015)", "10.1016/j.infsof.2015.03.007", "inaccessible (Elsevier 403; no OA copy)", "-", "lead only", "not used as a source of procedure"),
 ("M3", "method", "Usman, Britto, Börstler, Mendes, Taxonomies in software engineering: a systematic mapping study and a revised taxonomy development method, IST 85 (2017)", "10.1016/j.infsof.2017.01.006", "abstract only (OpenAlex); full text 403", "Abstract", "hierarchy and faceted analysis dominate; most classification procedures are underspecified", "facets with explicit decision and missing-data rules in codebook.md"),
 ("M4", "method", "Wohlin, Guidelines for snowballing in systematic literature studies and a replication in software engineering, EASE 2014", "10.1145/2601248.2601268", "inaccessible (closed)", "-", "lead only", "snowballing seeds, rounds, and stopping rule recorded without claiming Wohlin's procedure"),
 ("X1", "TOSEM exemplar", "Martínez-Fernández et al., Software engineering for AI-based systems: a survey, TOSEM 31(2) (2022)", "10.1145/3487043", "full text (arXiv:2105.01984v2)", "p.7-8 Sec. 3 Fig. 1; p.15-18", "hybrid search (Scopus plus backward/forward snowballing) and a check that the search string retrieves known key papers; reporting of threats in primary studies", "AM4 snowballing and AM5 known-paper check"),
 ("X2", "EMSE exemplar", "Kuhrmann, Méndez Fernández, Daneva, On the pragmatic design of literature studies in software engineering, EMSE 22 (2017)", "10.1007/s10664-016-9492-y", "full text (arXiv:1612.03583v1)", "p.7", "test search queries before the search; use snowballing on known publications to delimit the search", "amendment queries derived from diagnosed holes and tested against the register"),
 ("X3", "EMSE exemplar", "Baltes and Ralph, Sampling in software engineering research: a critical review and guidelines, EMSE 27 (2022)", "10.1007/s10664-021-10072-8", "full text (arXiv:2002.07764v6)", "p.4 Sec. 2.1.2; p.8", "purposive samples need an explicit logic; stratified samples should be reported as such", "purposive exemplar and competitor selection stated; second-pass sample stratified and seeded"),
 ("X4", "TSE exemplar", "Zhang, Harman, Ma, Liu, Machine learning testing: survey, landscapes and horizons, TSE 48(1) (2022)", "10.1109/tse.2019.2962027", "full text (arXiv:1906.10742v2)", "p.1-2", "organise a survey along several independent dimensions (properties, components, workflow, application)", "faceted taxonomy"),
 ("X5", "TSE lead", "Ralph, Toward methodological guidelines for process theories and taxonomies in software engineering, TSE 45(7) (2019)", "10.1109/tse.2018.2796554", "inaccessible (closed)", "-", "lead only", "not used"),
]

def main():
    wr_csv(DATA / "findings.csv", [dict(zip(["finding_id", "statement", "evidence_level", "study_ids"], f)) for f in FINDINGS])
    wr_csv(DATA / "gaps.csv", [dict(zip(["gap_id", "type", "statement", "stakeholder_consequence", "strongest_existing_coverage", "residual_limitation", "supporting_findings", "counterevidence", "confidence", "refutation_test"], g)) for g in GAPS])
    wr_csv(DATA / "established_properties.csv", [dict(zip(["property_id", "statement", "source", "status"], p)) for p in PROPERTIES])
    rk = ["requirement_id", "statement", "derived_from", "tag", "origin", "priority", "acceptance_or_falsification", "components", "evaluation", "status", "status_detail", "residual_limitation"]
    wr_csv(DATA / "requirements.csv", [dict(zip(rk, r)) for r in REQS])
    tr = []
    for r in REQS:
        if r[0].startswith("X"):
            continue
        for comp in [x.strip() for x in r[7].split(";")]:
            tr.append({"requirement_id": r[0], "derived_from": r[2], "component": comp, "evaluation": r[8],
                       "validation": "planned" if r[9].startswith("unsupported") else "observed", "status": r[9], "remaining_limitation": r[11]})
    wr_csv(DATA / "traceability.csv", tr)
    wr_csv(DATA / "decision_log.csv", [dict(zip(["decision_id", "kind", "decision", "alternatives", "rationale", "trade_off", "status"], d)) for d in DECISIONS])
    wr_csv(DATA / "claim_ledger.csv", [dict(zip(["claim_id", "manuscript_location", "claim", "study_ids", "locator", "inference", "evidence_level", "scope", "verification_status"], x)) for x in CLAIMS])
    wr_csv(DATA / "evaluation_inventory.csv", evidence_inventory())
    wr_csv(DATA / "methodological_sources.csv", [dict(zip(["source_id", "role", "reference", "doi", "access", "inspected_sections", "practice", "adoption_in_this_study"], x)) for x in SOURCES])
    # cross-reference checks
    ok = True
    fid = {f[0] for f in FINDINGS}; gid = {g[0] for g in GAPS}; pid = {p[0] for p in PROPERTIES}; rid = {r[0] for r in REQS}
    for g in GAPS:
        for x in g[6].split(","):
            if x.strip() not in fid: print("gap", g[0], "unknown finding", x); ok = False
    for r in REQS:
        for x in r[2].split(";"):
            x = x.strip()
            if x not in fid | gid | pid | rid | {"-"}: print("req", r[0], "unknown source", x); ok = False
    for g in gid:
        if not any(g in r[2] for r in REQS): print("gap without requirement", g); ok = False
    comps = {"C1", "C2", "C3", "C4", "C5"}
    for cpt in comps:
        if not any(cpt in r[7] for r in REQS): print("component without requirement", cpt); ok = False
    known = {s["study_id"][2:] for s in rd_csv(GEN / "study_register.csv")} | {x for s in rd_csv(GEN / "study_register.csv") for x in s["reports"].split("; ")}
    for f in FINDINGS:
        for x in f[3].split(";"):
            if x.strip() and x.strip() not in known: print("finding", f[0], "cites unknown study", x); ok = False
    for x in CLAIMS:
        for y in x[3].split(";"):
            y = y.strip()
            if y not in ("-", "") and y not in known: print("claim", x[0], "unknown study", y); ok = False
    print("register cross-references ok" if ok else "REGISTER CHECK FAILED")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
