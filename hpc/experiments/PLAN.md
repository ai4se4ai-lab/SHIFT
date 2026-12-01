# Experiment plan

Status: DRAFT — locked on: (date, after the user approves; changes after locking go to Amendments)

## Claims to support
<!-- One line per claim the paper will make. Each claim maps to >= 1 RQ below. -->
- C1:

## Research questions and hypotheses
<!-- RQ, hypothesis, and the decision rule that says whether the hypothesis is supported. -->
- RQ1:
  - H1:
  - Decision rule:

## Design
- Systems / methods compared (ours + baselines, with exact versions/configs):
- Datasets / benchmarks (source, version, split, size, licence; where they are staged):
- Metrics (definition, direction, implementation file):
- Seeds / repetitions:
- Matrix (spec file -> tasks): `hpc/experiments/<name>.json`
- Statistics: test, correction for multiple comparisons, effect size, confidence intervals (bootstrap?):
- Ablations / sensitivity:

## Compute budget
| Spec | Tasks | Resources / task | Smoke wall time | Est. full wall time | Est. GPU-h | Clusters |
|---|---|---|---|---|---|---|

## Readiness criteria (gate before paper writing)
- [ ] every planned task done (no failed/missing) or exclusion documented
- [ ] results reproduce across >= 2 seeds; variance reported
- [ ] decision rules evaluated; negative results recorded honestly
- [ ] numbers in `hpc/results/` regenerate from raw outputs with one command
- [ ] user approved moving to paper development

## Amendments
<!-- YYYY-MM-DD A1: what changed, why, and whether any result had been seen before the change. -->
