# Codebook: purpose and value of removable edit units

Fixed on 2026-11-25, before any unit of the sample was coded.

**Sample.** `results/processed/revision/manual_coding_sample.csv` holds 152 removable source units
(roles U or C): 100 agent and 52 reference. It is stratified by the rule-based category of
`analysis/revision/v2_checks.py` (seed 2026).

**Coding packet.** `analysis/revision/manual_coding_packet.py` writes the packet, blinded to
authorship (agent or reference), system, role (U or C), and rule-based category. For each unit the
coder sees:
- the issue statement;
- every unit of the same patch, with the units retained by the witness marked;
- the target unit's diff.

## Field 1: `code_mechanism` (exactly one)

| Code | Definition | Decision cue |
|---|---|---|
| `REDUNDANT` | Duplicates or re-implements behavior that a retained unit already provides for the issue's case: an alternative route, a second copy of the fix, or a step that a retained edit makes unnecessary. | Removing it leaves the retained repair fully in place, and the edit does nothing on paths the retained edit does not cover. |
| `GENERALIZE` | Extends the fix to sibling or analogous cases the retained edits do not cover (another method, class, backend, or argument form with the same defect). | It targets a different code path with the same root cause. |
| `DEFENSIVE` | Adds or tightens a guard, validation, type check, fallback, or exception handling for inputs or states the issue does not require. | Mainly `if`/`try` around existing behavior. |
| `MESSAGE` | Changes user-visible text without changing control flow: error or warning messages, deprecation text, `__repr__`, or log output. | Only strings change. |
| `COSMETIC` | Behavior-preserving change: comments, docstrings, formatting, renaming, reordering, imports or helpers whose removal leaves behavior identical. | No observable behavior change. |
| `LEFTOVER` | Debugging or exploration residue: unused variables, helpers or imports, prints, unreachable code. | It has no purpose in the final design. |
| `OTHER` | A behavioral change that fits none of the codes above. | Describe it in `notes`. |

**Precedence when several codes fit.** Apply them in this order:
1. `LEFTOVER`
2. `COSMETIC`
3. `MESSAGE`
4. `REDUNDANT`
5. `GENERALIZE`
6. `DEFENSIVE`
7. `OTHER`

An unused import counts as `LEFTOVER` only if it was introduced for something that no longer exists. Otherwise it is `COSMETIC`. A unit that removes an import a retained edit still needs cannot occur, because dependency closure rules it out.

## Field 2: `code_value_beyond_tests` (exactly one)

| Code | Definition |
|---|---|
| `NONE` | No plausible value: redundant duplication, residue, or noise. Removing it improves the patch. |
| `READABILITY` | Value only for readers (documentation, naming, formatting). It does not affect behavior. |
| `PLAUSIBLE` | Plausible behavioral value for a requirement the tests do not check (robustness, a sibling case, a clearer message). Whether to keep it is a maintainer's judgment. |
| `NEEDED` | The issue statement, read as a specification, requires this edit for a complete fix, but the tests do not check it. The "removable" role then reflects a test gap. |
| `UNCLEAR` | The context shown cannot decide the question. |

`NEEDED` requires textual support in the issue, such as the issue naming the case the edit handles. Plausibility alone is not enough.

## Procedure and reporting

- **Coding.** Code each item independently, using only the packet. Record a one-line rationale in `notes`.
- **Unblinding.** Join the codes to authorship, role, and category only after all items are coded.
- **Estimation.** Report proportions with post-stratification weights (population size of each
  agent/reference × category stratum over its sample size). Report Wilson intervals for the
  unweighted counts.
- **Coder.** The first pass was produced by an AI coder (Claude Code, Anthropic) following this
  codebook, with `coder=ai-claude`. The author should verify or recode it before publication; a
  second independent human coder and Cohen's kappa would strengthen it further. The manuscript
  states the coder's identity.

## Amendment A1: adjudication against the full issue text (2026-11-25, during coding)

The packet truncates issue statements to 900 characters. After the first pass, and before
unblinding, every `PLAUSIBLE` code whose issue had been truncated (30 units from 14 issues) was
re-checked against the full issue statement, applying the `NEEDED` rule unchanged. Four codes
changed from `PLAUSIBLE` to `NEEDED`:
- item 15: the issue asks for the `else` clause for `imprec` as well as `reprec`;
- items 93 and 145: the issue states that `bulk_create` is also affected;
- item 135: the issue describes the overwritten `handler` variable.

No other code changed. Codes other than `PLAUSIBLE` were not re-adjudicated.
