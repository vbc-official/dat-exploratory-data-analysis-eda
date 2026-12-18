# Structured Exploratory Data Analysis (EDA) for Messy Datasets (Phân tích dữ liệu khám phá (EDA) có cấu trúc cho tập dữ liệu thô)

> **Category / Danh mục:** Data Analytics & Spreadsheets | **Repository:** `vbc-official/dat-exploratory-data-analysis-eda` | **License:** MIT

- **EN:** Performs systematic exploratory data analysis on raw CSV, Parquet, or SQL extracts to profile schemas, quantify missingness, detect outliers, and surface actionable data quality issues before modeling.
- **VI:** **Phân tích dữ liệu khám phá (EDA) có cấu trúc cho tập dữ liệu thô** - Thực hiện phân tích dữ liệu khám phá có hệ thống trên file CSV, Parquet hoặc SQL để đánh giá cấu trúc bảng, tỷ lệ thiếu dữ liệu, giá trị ngoại lai và phát hiện lỗi chất lượng trước khi mô hình hóa.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Structured Exploratory Data Analysis (EDA) for Messy Datasets** (**Phân tích dữ liệu khám phá (EDA) có cấu trúc cho tập dữ liệu thô**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 6-Step Workflow / Quy trình 6 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Receiving a new, undocumented CSV, Excel, or database export before building dashboards or ML models.
- Investigating unexpected metric shifts by profiling underlying distributions, duplicates, and null spikes.
- Establishing baseline summary statistics and data quality contracts for downstream analytics pipelines.

**Sample Prompts (EN / VI):**
- *"Use `dat-exploratory-data-analysis-eda` to execute Structured Exploratory Data Analysis (EDA) for Messy Datasets for my current project."*
- *"Áp dụng skill `dat-exploratory-data-analysis-eda` (Phân tích dữ liệu khám phá (EDA) có cấu trúc cho tập dữ liệu thô) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Structured Exploratory Data Analysis (EDA) for Messy Datasets."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Profile structure and grain first: verify primary keys, row counts, and duplicate rates before computing aggregates.
- Separate structural missingness (expected nulls) from data-pipeline failures or unrecorded events.
- Inspect both parametric (mean, std) and robust (median, IQR, percentiles) statistics so skew and outliers do not mislead.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Dataset File or Query** | Path to CSV/Parquet/Excel file or SQL table reference with read access. |
| **Expected Entity Grain** | What one row represents (e.g., one order line, one user-day, one event). |
| **Business Question** | Primary decision or hypothesis the dataset is meant to inform. |
| **Key Columns List** | Identifier, timestamp, target metric, and primary segmentation columns. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Dataset File or Query": "<Path to CSV/Parquet/Excel file or SQL table refe>",
  "Expected Entity Grain": "<What one row represents (e.g., one order line, o>",
  "Business Question": "<Primary decision or hypothesis the dataset is me>",
  "Key Columns List": "<Identifier, timestamp, target metric, and primar>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Ingest and Verify Grain
  - Load a bounded sample and full schema; check row count, column count, and inferred data types.
  - Test uniqueness of the expected primary key or composite key and quantify exact duplicate rows.

### Step 2: Audit Missingness and Sentinel Values
  - Compute null counts and percentages per column, including blank strings, 'N/A', '-1', or '1970-01-01' sentinels.
  - Check whether missingness correlates with specific dates, regions, or categories.

### Step 3: Profile Numeric and Date Distributions
  - Calculate min, p01, p25, median, p75, p99, max, mean, and standard deviation for numeric fields.
  - Verify date ranges, timezone consistency, future-dated records, and gaps in daily or monthly volume.

### Step 4: Inspect Categorical Cardinality and Drift
  - List top-N values and tail counts for categorical columns to catch casing variants, trailing spaces, or unmapped codes.
  - Flag high-cardinality IDs or free-text fields mistakenly typed as categories.

### Step 5: Cross-Field Consistency and Outlier Review
  - Run domain sanity checks (e.g., end_date >= start_date, net_revenue <= gross_revenue, quantity > 0).
  - Isolate extreme outliers using IQR or z-score bounds and classify them as data errors vs valid tail events.

### Step 6: Synthesize Findings and Next Actions
  - Produce a concise EDA summary table with severity-ranked data issues and remediation recommendations.
  - Document safe filtering rules and assumptions required before downstream reporting or modeling.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- IQR Outlier Fence: lower = Q1 - 1.5 * IQR, upper = Q3 + 1.5 * IQR (use 3.0 * IQR for extreme anomalies).
- Duplicate Rate = (total_rows - distinct_key_rows) / total_rows; investigate immediately if > 0% on a claimed primary key.
- Always inspect p01 and p99 alongside min/max to distinguish single-row corruption from broad distribution shift.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Computing means on heavily right-skewed revenue or latency columns without checking median and p95.
- [!] Ignoring string whitespace or mixed casing ('US', 'us', 'US ') that silently splits group-by totals.
- [!] Dropping null rows blindly without verifying whether nulls represent zero-activity users or broken tracking.

### Verification Checklist
- [ ] Schema and grain verification report with primary key uniqueness results.
- [ ] Per-column profiling summary (type, null %, distinct count, min/median/p99/max).
- [ ] Prioritized list of data anomalies, sentinel values, and cross-field rule violations.
- [ ] Recommended cleaning rules and safe filter conditions for downstream analysis.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/dat-exploratory-data-analysis-eda.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\dat-exploratory-data-analysis-eda` (Windows) or `~/.gemini/config/plugins/dat-exploratory-data-analysis-eda` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/dat-exploratory-data-analysis-eda/` into `.agents/skills/dat-exploratory-data-analysis-eda` or `.claude/skills/dat-exploratory-data-analysis-eda`.

### Repository Layout / Cấu trúc tệp
```text
dat-exploratory-data-analysis-eda/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/dat-exploratory-data-analysis-eda/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
