# ACM Digital Library queries (same concepts as Scopus/OpenAlex/IEEE Xplore runs)

Paste each query into ACM DL Advanced Search > Edit Search (query syntax). Each concept block is matched in title, abstract, or author keywords.

Filters: Publication date 01/2009 to 11/2026 (cutoff 28 Nov 2026); Collection: The ACM Full-Text Collection; no content-type filter at search time (screen front matter out with E3).

## Q1 - reduction

```
(Title:("delta debugging" OR "program reduction" OR "change reduction" OR "test case reduction" OR "cause reduction") OR Abstract:("delta debugging" OR "program reduction" OR "change reduction" OR "test case reduction" OR "cause reduction") OR Keyword:("delta debugging" OR "program reduction" OR "change reduction" OR "test case reduction" OR "cause reduction")) AND (Title:(patch OR "code change" OR "code changes" OR commit OR "bug fix" OR regression) OR Abstract:(patch OR "code change" OR "code changes" OR commit OR "bug fix" OR regression) OR Keyword:(patch OR "code change" OR "code changes" OR commit OR "bug fix" OR regression))
```

## Q2 - untangling

```
(Title:("tangled change" OR "tangled changes" OR "tangled commit" OR "tangled commits" OR "untangling" OR "composite commit" OR "composite commits" OR "atomic commits") OR Abstract:("tangled change" OR "tangled changes" OR "tangled commit" OR "tangled commits" OR "untangling" OR "composite commit" OR "composite commits" OR "atomic commits") OR Keyword:("tangled change" OR "tangled changes" OR "tangled commit" OR "tangled commits" OR "untangling" OR "composite commit" OR "composite commits" OR "atomic commits")) AND (Title:(commit OR commits OR "code review" OR "version control" OR changeset) OR Abstract:(commit OR commits OR "code review" OR "version control" OR changeset) OR Keyword:(commit OR commits OR "code review" OR "version control" OR changeset))
```

## Q3 - history slicing

```
(Title:("history slicing" OR "semantic slicing" OR "change slicing" OR "semantic history") OR Abstract:("history slicing" OR "semantic slicing" OR "change slicing" OR "semantic history") OR Keyword:("history slicing" OR "semantic slicing" OR "change slicing" OR "semantic history")) AND (Title:(commit OR commits OR "version history" OR "code changes" OR tests) OR Abstract:(commit OR commits OR "version history" OR "code changes" OR tests) OR Keyword:(commit OR commits OR "version history" OR "code changes" OR tests))
```

## Q4 - agent patches

```
(Title:("coding agent" OR "coding agents" OR "software engineering agent" OR "software engineering agents" OR "SWE-agent" OR agentic OR "LLM-based agent" OR "LLM-based agents") OR Abstract:("coding agent" OR "coding agents" OR "software engineering agent" OR "software engineering agents" OR "SWE-agent" OR agentic OR "LLM-based agent" OR "LLM-based agents") OR Keyword:("coding agent" OR "coding agents" OR "software engineering agent" OR "software engineering agents" OR "SWE-agent" OR agentic OR "LLM-based agent" OR "LLM-based agents")) AND (Title:("SWE-bench" OR "issue resolution" OR "GitHub issues" OR "repository-level") OR Abstract:("SWE-bench" OR "issue resolution" OR "GitHub issues" OR "repository-level") OR Keyword:("SWE-bench" OR "issue resolution" OR "GitHub issues" OR "repository-level")) AND (Title:(patch OR patches) OR Abstract:(patch OR patches) OR Keyword:(patch OR patches))
```

## Q5 - minimal and unnecessary edits

```
(Title:("patch minimization" OR "minimal patch" OR "minimal patches" OR "concise patch" OR "unnecessary changes" OR "unnecessary edits" OR "irrelevant changes" OR "patch simplification" OR "dataset purification" OR "bloated patch" OR "code slop") OR Abstract:("patch minimization" OR "minimal patch" OR "minimal patches" OR "concise patch" OR "unnecessary changes" OR "unnecessary edits" OR "irrelevant changes" OR "patch simplification" OR "dataset purification" OR "bloated patch" OR "code slop") OR Keyword:("patch minimization" OR "minimal patch" OR "minimal patches" OR "concise patch" OR "unnecessary changes" OR "unnecessary edits" OR "irrelevant changes" OR "patch simplification" OR "dataset purification" OR "bloated patch" OR "code slop")) AND (Title:(repair OR bug OR fix OR patch OR patches) OR Abstract:(repair OR bug OR fix OR patch OR patches) OR Keyword:(repair OR bug OR fix OR patch OR patches))
```

## Q6 - patch correctness

```
(Title:("overfitting patch" OR "overfitting patches" OR "patch correctness" OR "plausible patch" OR "plausible patches") OR Abstract:("overfitting patch" OR "overfitting patches" OR "patch correctness" OR "plausible patch" OR "plausible patches") OR Keyword:("overfitting patch" OR "overfitting patches" OR "patch correctness" OR "plausible patch" OR "plausible patches")) AND (Title:("program repair") OR Abstract:("program repair") OR Keyword:("program repair"))
```

## Q7 - impact analysis

```
(Title:("change impact analysis" OR "atomic changes") OR Abstract:("change impact analysis" OR "atomic changes") OR Keyword:("change impact analysis" OR "atomic changes")) AND (Title:(test OR tests OR regression) OR Abstract:(test OR tests OR regression) OR Keyword:(test OR tests OR regression))
```

## Q8 - SWE-bench patch studies

```
(Title:("SWE-bench") OR Abstract:("SWE-bench") OR Keyword:("SWE-bench")) AND (Title:(patch OR patches) OR Abstract:(patch OR patches) OR Keyword:(patch OR patches)) AND (Title:(quality OR correctness OR empirical OR study OR analysis) OR Abstract:(quality OR correctness OR empirical OR study OR analysis) OR Keyword:(quality OR correctness OR empirical OR study OR analysis))
```

## N1 - agent over-editing

```
(Title:("over-editing" OR "over-edit" OR "unneeded edits" OR "unnecessary code" OR "patch verbosity" OR "verbose patches") OR Abstract:("over-editing" OR "over-edit" OR "unneeded edits" OR "unnecessary code" OR "patch verbosity" OR "verbose patches") OR Keyword:("over-editing" OR "over-edit" OR "unneeded edits" OR "unnecessary code" OR "patch verbosity" OR "verbose patches")) AND (Title:(patch OR patches OR agent OR agents) OR Abstract:(patch OR patches OR agent OR agents) OR Keyword:(patch OR patches OR agent OR agents))
```

## N2 - failure-inducing change isolation

```
(Title:("failure-inducing changes" OR "failure inducing changes") OR Abstract:("failure-inducing changes" OR "failure inducing changes") OR Keyword:("failure-inducing changes" OR "failure inducing changes")) AND (Title:(isolation OR minimization OR "delta debugging") OR Abstract:(isolation OR minimization OR "delta debugging") OR Keyword:(isolation OR minimization OR "delta debugging"))
```

## N3 - contracts for agent edits

```
(Title:("behavioral contract" OR "executable specification" OR "edit boundary" OR "boundary contracts") OR Abstract:("behavioral contract" OR "executable specification" OR "edit boundary" OR "boundary contracts") OR Keyword:("behavioral contract" OR "executable specification" OR "edit boundary" OR "boundary contracts")) AND (Title:("coding agent" OR "coding agents" OR "program repair") OR Abstract:("coding agent" OR "coding agents" OR "program repair") OR Keyword:("coding agent" OR "coding agents" OR "program repair"))
```

## N4 - hunk-level necessity

```
(Title:(hunk OR hunks OR "change elements") OR Abstract:(hunk OR hunks OR "change elements") OR Keyword:(hunk OR hunks OR "change elements")) AND (Title:(necessary OR relevant OR irrelevant OR essential) OR Abstract:(necessary OR relevant OR irrelevant OR essential) OR Keyword:(necessary OR relevant OR irrelevant OR essential)) AND (Title:(tests OR execution) OR Abstract:(tests OR execution) OR Keyword:(tests OR execution)) AND (Title:(patch OR commit) OR Abstract:(patch OR commit) OR Keyword:(patch OR commit))
```

## N5 - patch explanation and agent pull requests

```
(Title:("patch explanation" OR "explaining patches" OR "agentic pull requests" OR "agent-generated pull requests") OR Abstract:("patch explanation" OR "explaining patches" OR "agentic pull requests" OR "agent-generated pull requests") OR Keyword:("patch explanation" OR "explaining patches" OR "agentic pull requests" OR "agent-generated pull requests")) AND (Title:(review OR acceptance) OR Abstract:(review OR acceptance) OR Keyword:(review OR acceptance))
```
