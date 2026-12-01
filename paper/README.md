# paper/ — paper development workspace (paper-orchestra-hpc)

| Path | Content |
|---|---|
| `raw_materials/idea.md` | method, contributions, claims (from the codebase; confirmed by the authors) |
| `raw_materials/experimental_log.md` | every result used in the paper, each with its source file in `hpc/results/` |
| `outline.json` | plotting plan, literature plan, section plan |
| `literature/` | candidates, verified papers, `citation_map.json`, `references.bib` |
| `figures/scripts/` | one script per data figure (reads `hpc/results/`, writes `latex/figures/`) |
| `latex/` | the manuscript built on your template (`main.tex`, `references.bib`, `figures/`) |
| `reviews/` | reviewer JSON per round, refinement worklog, decisions |
| `final/vN/` | delivered versions (PDF + sources) |
| `paper-to-code-map.md` | where every section, table and number comes from |
