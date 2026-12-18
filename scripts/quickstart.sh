#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="201"
SKILL_SLUG="dat-exploratory-data-analysis-eda"
REPO_URL="https://github.com/vbc-official/dat-exploratory-data-analysis-eda.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Dataset File or Query" "Path to CSV/Parquet/Excel file or SQL table reference with read access."
  printf '  - %s: %s\n' "Expected Entity Grain" "What one row represents (e.g., one order line, one user-day, one event)."
  printf '  - %s: %s\n' "Business Question" "Primary decision or hypothesis the dataset is meant to inform."
  printf '  - %s: %s\n' "Key Columns List" "Identifier, timestamp, target metric, and primary segmentation columns."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Schema and grain verification report with primary key uniqueness results."
  printf '%s\n' "2. [ ] Per-column profiling summary (type, null %, distinct count, min/median/p99/max)."
  printf '%s\n' "3. [ ] Prioritized list of data anomalies, sentinel values, and cross-field rule violations."
  printf '%s\n' "4. [ ] Recommended cleaning rules and safe filter conditions for downstream analysis."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
