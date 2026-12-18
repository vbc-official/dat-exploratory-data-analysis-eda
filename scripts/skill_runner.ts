import fs from "node:fs";
import path from "node:path";

export interface SkillInputSpec {
  field: string;
  detail: string;
}

export interface WorkflowStepSpec {
  stepTitle: string;
  actions: string[];
}

export interface SkillSpecification {
  id: string;
  slug: string;
  title: string;
  description: string;
  category: string;
  language: string;
  inputsRequired: SkillInputSpec[];
  workflowSteps: WorkflowStepSpec[];
  rules: string[];
  pitfalls: string[];
  checklist: string[];
}

export interface ValidationSummary {
  slug: string;
  ready: boolean;
  readinessPercent: number;
  presentFields: string[];
  missingFields: string[];
}

export const SKILL_SPEC: SkillSpecification = {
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
};

export function createInputTemplate(): Record<string, string> {
  const template: Record<string, string> = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    template[item.field] = "";
  }
  return template;
}

export function validateSkillInput(payload: Record<string, unknown>): ValidationSummary {
  const presentFields: string[] = [];
  const missingFields: string[] = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const raw = payload[item.field];
    const hasValue = raw !== undefined && raw !== null && String(raw).trim().length > 0;
    if (hasValue) presentFields.push(item.field);
    else missingFields.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const readinessPercent = total > 0 ? Math.round((presentFields.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missingFields.length === 0, readinessPercent, presentFields, missingFields };
}

function runCli(): void {
  const args = process.argv.slice(2);
  if (args.includes("--checklist")) {
    console.log(SKILL_SPEC.checklist.map((item, idx) => `${idx + 1}. [ ] ${item}`).join("\n"));
    return;
  }
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const outPath = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(outPath, JSON.stringify(createInputTemplate(), null, 2) + "\n", "utf8");
    console.log("Wrote template:", outPath);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const parsed = JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")) as Record<string, unknown>;
    const result = validateSkillInput(parsed);
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    inputs: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (process.argv[1] && process.argv[1].endsWith("skill_runner.ts")) {
  runCli();
}
