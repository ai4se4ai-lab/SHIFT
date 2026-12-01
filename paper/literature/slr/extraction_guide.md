# Full-text screening and data extraction guide (SLR, v5)

Each record in your batch gets ONE full-text decision line and, if included, ONE extraction line.

## Full text
Try, in order: the open-access PDF/HTML via the DOI landing page or arXiv (search arXiv by title if no
arXiv id), Semantic Scholar/OpenAlex open-access links. Read at least the abstract, introduction,
approach and evaluation sections. If no full text is reachable, decide from the abstract and venue page
and set `"full_text_unavailable": true`. Never invent content you did not read.

Decision line (append to your decisions file):
`{"id","stage":"full_text","decision":"include"|"exclude","criteria":[...],"reason","screener",
 "quality":{"QC1":0|0.5|1,"QC2":..,"QC3":..,"QC4":..,"QC5":..},"full_text_unavailable":bool}`
Apply criteria.json (I1-I3, E1-E5) and clarification C1 (a preprint whose peer-reviewed version exists
satisfies I3). At full text, include only studies whose MAIN contribution meets I1. Patch-correctness
classifiers that judge a whole patch are included (theme patch-correctness). Change impact analysis is
included only if it reasons about the effect of individual parts of a change on behavior or tests
(theme impact-analysis); pure regression-test selection is excluded (I1).

## Extraction line (only for includes; append to your extraction file)
JSON with these keys. Use ONLY the controlled values below; several values are joined with ";".
- `id`, `title`, `year`, `venue`
- `theme`: reduction | untangling | history-slicing | minimal-repair | patch-correctness | agent-patch-study | apr-patch-study | impact-analysis | test-adequacy | other
- `unit_of_analysis`: commit | changeset | hunk | line-or-statement | ast-node | change-element | method-or-file | whole-patch | trajectory
- `evidence_source`: test-execution | counterfactual-execution | static-dependency | dynamic-dependency | similarity-or-metrics | learned-model | llm-judgment | human-annotation | formal-reasoning
- `oracle`: project-tests | generated-tests | developer-patch | human-labels | specification | none
- `output`: reduced-change | partition | slice | per-part-label | patch-verdict | ranking | affected-set | measurement | refined-patch
- `guarantee`: 1-minimality | minimality-under-assumption | soundness-or-safety | none (empirical only)
- `patch_source`: human | apr-tool | llm | coding-agent | mixed
- `handles_dependencies`: yes | partial | no   (does the approach respect dependencies between parts of a change?)
- `separates_goal_and_preservation`: yes | no   (distinguishes the fix requirement from preserving existing behavior?)
- `per_part_explanation`: yes | no   (reports why each part is kept/removed, not only the final change?)
- `evaluation`: benchmark or dataset names (free text, short), `metrics` (short), `baselines` (short)
- `key_results`: one sentence quoting the paper's own numbers
- `limitations`: one sentence, the paper's own stated limitations
- `relation_to_SHIFT`: one sentence: what it shares with, and how it differs from, contract-relative counterfactual edit analysis of agent patches (SHIFT: decomposes a final patch into dependency-closed edit units, executes withdrawals and a dependency-aware ddmin against goal and preservation tests, assigns per-edit roles, proves minimality guarantees under a monotonicity assumption, and probes preservation with supplementary tests)
- `quality_score`: sum of QC1-QC5 (0-5)
