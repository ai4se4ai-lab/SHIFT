#!/usr/bin/env bash
# Regenerate every derived file of the v4 taxonomy artifact from the stored inputs and run all checks.
# Network access is needed only for scripts/search_v4.py, which is NOT re-run here (its raw outputs are stored in ../raw).
set -euo pipefail
cd "$(dirname "$0")"
python3 build_register.py      # hits -> records (reproduces the historical 1,572 ids), amendment and digital-library streams
python3 import_dl_decisions.py # decisions of the IEEE Xplore and ACM Digital Library stream
python3 build_all.py           # decision ledger, flow, study register, coding matrix, summary, TeX macros, 30+ checks
python3 registers.py           # findings, gaps, requirements, traceability, decisions, claims, evidence inventory
python3 known_paper_recall.py  # search-validity check against the 41-study known set
python3 check_manuscript.py    # numbers quoted in docs/JSS/v4/main.tex equal the generated values
