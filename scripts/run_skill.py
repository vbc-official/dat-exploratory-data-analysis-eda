#!/usr/bin/env python3
"""Python runner and input validator for dat-exploratory-data-analysis-eda."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "201",
  "slug": "dat-exploratory-data-analysis-eda",
  "title": "Structured Exploratory Data Analysis (EDA) for Messy Datasets",
  "description": "Performs systematic exploratory data analysis on raw CSV, Parquet, or SQL extracts to profile schemas, quantify missingness, detect outliers, and surface actionable data quality issues before modeling.",
  "category": "Data Analytics & Spreadsheets",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Dataset File or Query",
      "detail": "Path to CSV/Parquet/Excel file or SQL table reference with read access."
    },
    {
      "field": "Expected Entity Grain",
      "detail": "What one row represents (e.g., one order line, one user-day, one event)."
    },
    {
      "field": "Business Question",
      "detail": "Primary decision or hypothesis the dataset is meant to inform."
    },
    {
      "field": "Key Columns List",
      "detail": "Identifier, timestamp, target metric, and primary segmentation columns."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Ingest and Verify Grain",
      "actions": [
        "Load a bounded sample and full schema; check row count, column count, and inferred data types.",
        "Test uniqueness of the expected primary key or composite key and quantify exact duplicate rows."
      ]
    },
    {
      "stepTitle": "Audit Missingness and Sentinel Values",
      "actions": [
        "Compute null counts and percentages per column, including blank strings, 'N/A', '-1', or '1970-01-01' sentinels.",
        "Check whether missingness correlates with specific dates, regions, or categories."
      ]
    },
    {
      "stepTitle": "Profile Numeric and Date Distributions",
      "actions": [
        "Calculate min, p01, p25, median, p75, p99, max, mean, and standard deviation for numeric fields.",
        "Verify date ranges, timezone consistency, future-dated records, and gaps in daily or monthly volume."
      ]
    },
    {
      "stepTitle": "Inspect Categorical Cardinality and Drift",
      "actions": [
        "List top-N values and tail counts for categorical columns to catch casing variants, trailing spaces, or unmapped codes.",
        "Flag high-cardinality IDs or free-text fields mistakenly typed as categories."
      ]
    },
    {
      "stepTitle": "Cross-Field Consistency and Outlier Review",
      "actions": [
        "Run domain sanity checks (e.g., end_date >= start_date, net_revenue <= gross_revenue, quantity > 0).",
        "Isolate extreme outliers using IQR or z-score bounds and classify them as data errors vs valid tail events."
      ]
    },
    {
      "stepTitle": "Synthesize Findings and Next Actions",
      "actions": [
        "Produce a concise EDA summary table with severity-ranked data issues and remediation recommendations.",
        "Document safe filtering rules and assumptions required before downstream reporting or modeling."
      ]
    }
  ],
  "rules": [
    "IQR Outlier Fence: lower = Q1 - 1.5 * IQR, upper = Q3 + 1.5 * IQR (use 3.0 * IQR for extreme anomalies).",
    "Duplicate Rate = (total_rows - distinct_key_rows) / total_rows; investigate immediately if > 0% on a claimed primary key.",
    "Always inspect p01 and p99 alongside min/max to distinguish single-row corruption from broad distribution shift."
  ],
  "pitfalls": [
    "Computing means on heavily right-skewed revenue or latency columns without checking median and p95.",
    "Ignoring string whitespace or mixed casing ('US', 'us', 'US ') that silently splits group-by totals.",
    "Dropping null rows blindly without verifying whether nulls represent zero-activity users or broken tracking."
  ],
  "checklist": [
    "Schema and grain verification report with primary key uniqueness results.",
    "Per-column profiling summary (type, null %, distinct count, min/median/p99/max).",
    "Prioritized list of data anomalies, sentinel values, and cross-field rule violations.",
    "Recommended cleaning rules and safe filter conditions for downstream analysis."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def export_markdown_report(payload: Dict[str, Any], out_path: Path) -> None:
    """Write a complete Markdown audit and checklist report to disk."""
    validation = validate_payload(payload)
    sections = [
        render_runbook(payload),
        "",
        "## Readiness Assessment",
        f"- Ready: {validation['ready']}",
        f"- Readiness Score: {validation['readinessPercent']}%",
        f"- Missing Fields: {', '.join(validation['missingFields']) or 'None'}",
        "",
        "## Key Rules & Guardrails",
    ]
    for rule in SKILL_SPEC["rules"]:
        sections.append(f"- {rule}")
    sections.append("")
    sections.append("## Common Pitfalls")
    for pitfall in SKILL_SPEC["pitfalls"]:
        sections.append(f"- {pitfall}")
    out_path.write_text("\n".join(sections) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
