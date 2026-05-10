readme = """# 🏥 NHS Workforce & Operational KPI Dashboard
### Project 4 | Role: Senior Business Analyst | Domain: NHS Healthcare

---

## 📌 What This Project Is About

This project simulates the analytical challenge described in a real
NHS Senior Business Analyst job description — joining an organisation
with no existing data function and building analytical capability
from first principles.

Starting with raw, fragmented data across three domains (workforce,
A&E performance, bed occupancy), this project delivers:

1. A KPI framework designed from scratch with clinical thresholds
2. A structured SQL database across three normalised tables
3. A professionally formatted executive Excel report with RAG ratings
4. A live interactive dashboard for operational and strategic decisions

---

## 🏗️ Project Architecture
---

## 📂 Dataset

- **Source:** Realistic synthetic data mirroring NHS England statistics
- **Real equivalents:** NHS Digital Workforce Statistics,
  NHS England A&E Attendances, NHS Bed Availability & Occupancy
- **Coverage:** 20 NHS Trusts · 7 Regions · 12 months (Jan–Dec 2023)
- **Tables:** workforce (240 rows), ae_performance (240), bed_occupancy (240)

---

## 📐 KPI Framework — Built From First Principles

No existing framework was used. All KPIs were defined independently:

| KPI | Category | Target | Warning | Critical |
|---|---|---|---|---|
| Vacancy Rate | Workforce | ≤5% | ≤8% | >12% |
| Nursing Vacancy Rate | Workforce | ≤5% | ≤10% | >15% |
| Sickness Absence Rate | Workforce | ≤3.5% | ≤5% | >7% |
| Bank & Agency Rate | Workforce | ≤8% | ≤15% | >25% |
| A&E 4 Hour Target | Operational | ≥95% | ≥85% | <75% |
| Bed Occupancy Rate | Operational | ≤85% | ≤92% | >95% |
| Average Length of Stay | Operational | ≤4.5 days | ≤6 days | >8 days |
| Staff to Patient Ratio | Strategic | ≥8 | ≥6 | <4 |

All thresholds are grounded in NHS England published guidance and
peer-reviewed literature — documented in the KPI Definitions
sheet of the Excel report.

---

## 🗄️ SQL — Analytical Queries

Five production-ready SQL queries written as standalone .sql files
(T-SQL and PostgreSQL compatible):

1. **Trust KPI Scorecard** — annual averages across all metrics per trust
2. **Monthly Trend Analysis** — national performance over time
3. **Regional Benchmarking** — with RANK() window function
4. **Winter Pressure Analysis** — diagnostic comparison of seasonal impact
5. **Risk Flagging Query** — CEO Monday morning view with RAG ratings

---

## 📊 Excel Report — 4 Sheets

Built with openpyxl. Fully formatted for board-level presentation:

- **Sheet 1: Executive Summary** — regional RAG overview, readable in 60 seconds
- **Sheet 2: Trust Scorecard** — all 20 trusts with colour-coded KPI ratings
- **Sheet 3: Monthly Trends** — performance changes with auto trend notes
- **Sheet 4: KPI Definitions** — full governance documentation

---

## 📈 Dashboard — 5 Tabs

Built with Streamlit and Plotly. Deployable as a live public link:

- **Tab 1: Regional Overview** — bar charts and radar comparison
- **Tab 2: Workforce** — vacancy distribution, sickness vs agency scatter
- **Tab 3: A&E Performance** — trend line, trust comparison, winter impact
- **Tab 4: Bed Occupancy** — occupancy trend, length of stay correlation
- **Tab 5: Risk Register** — board-ready risk table with CSV download

---

## 🔍 Key Findings

1. 80% of trusts (16 of 20) are in CRITICAL status in the most
   recent month — multiple KPIs simultaneously in RED zone
2. Every region is below the 95% A&E target — national average
   sits between 76–79%, indicating systemic operational pressure
3. Winter months drive a measurable deterioration in A&E performance
   and bed occupancy — consistent with NHS winter pressure patterns
4. High sickness rates and high agency usage appear correlated —
   trusts with more absent staff rely more heavily on expensive
   temporary cover, compounding financial pressure
5. Leeds Teaching Hospitals shows the highest average vacancy rate
   at 17.8% — significantly above the 12% critical threshold

---

## 🛠️ Tools Used

| Tool | Purpose |
|---|---|
| Python 3 | Core programming language |
| Pandas | Data manipulation and aggregation |
| SQLite3 | Relational database (T-SQL compatible syntax) |
| SQL | 5 analytical queries in standalone .sql files |
| openpyxl | Excel report generation with formatting |
| Streamlit | Interactive web dashboard |
| Plotly | Interactive charts and visualisations |

---

## ⚙️ How To Run

```bash
# Step 1 — Install dependencies
pip install pandas plotly streamlit openpyxl requests sqlalchemy

# Step 2 — Generate data and build database
python loader.py

# Step 3 — Generate Excel report
python excel_report.py

# Step 4 — Launch dashboard
python -m streamlit run dashboard.py
```

---

## 💡 Key Concepts Demonstrated

| Concept | Where Demonstrated |
|---|---|
| KPI framework design from first principles | kpi_framework.py |
| Relational database design | loader.py + sql/create_tables.sql |
| Analytical SQL with JOINs and window functions | sql/kpi_queries.sql |
| RAG traffic light reporting | excel_report.py + dashboard.py |
| Executive vs operational reporting layers | 4 Excel sheets + 5 dashboard tabs |
| Diagnostic analysis (winter pressure) | sql/kpi_queries.sql Query 4 |
| Data governance documentation | KPI Definitions sheet |

---

*Designed to mirror the day-one analytical challenge of a standalone*
*Senior Business Analyst role in an NHS organisation with no*
*existing data function.*
"""
