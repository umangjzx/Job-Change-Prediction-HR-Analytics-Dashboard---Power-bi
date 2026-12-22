# Job Change Prediction – HR Analytics Power BI Dashboard

This project is an interactive **HR Analytics Dashboard** built in **Microsoft Power BI** to analyze and understand **candidate job change behavior** using the `aug_train.csv` dataset.

The dashboard helps HR teams and stakeholders identify:
- Which candidates are more likely to **change jobs**
- How **experience, training hours, education, company type/size, and city** impact job change decisions
- Which segments of the workforce are at **higher risk** of switching

---

## 🚀 Project Highlights

- Built a **Job Change Prediction – HR Analytics Dashboard** in Power BI  
- Cleaned and transformed the raw dataset (`aug_train.csv`) using **Power Query**  
- Created **DAX measures** for core KPIs like:
  - Total Candidates  
  - Job Switchers  
  - Non-Switchers  
  - Switch %  
  - Average Training Hours  
- Designed a **professional HR-themed UI** with:
  - Slicers synced across pages (gender, education, experience, company type)  
  - Consistent color scheme (e.g., Green → Won’t Change, Red → Will Change)  
  - Data labels, titles, and section headers for better storytelling  

---

## Architecture

Data flow of the dashboard and of the repo's verification script (derived from the `.pbix`, `analysis/` and `.github/workflows/ci.yml`).

```mermaid
flowchart LR
    src["aug_train.csv<br/>candidate records"] --> pq["Power Query<br/>cleaning, blanks to Unknown"]
    pq --> tbl["aug_train table<br/>inside the .pbix"]
    tbl --> dax["DAX measures<br/>Total Candidates, Job Switchers,<br/>Switch %, Avg Training Hours"]
    dax --> p1["Job Change Overview"]
    dax --> p2["Demographics Analysis"]
    dax --> p3["Employment and Training Insights"]
    dax --> p4["City and Development Index"]
    tbl --> ver["analysis/verify_kpis.py<br/>PBIXRay reads the table"]
    ver --> res["results/verified_kpis.json"]
    res --> tst["tests/test_kpis.py"]
    tst --> ci["GitHub Actions CI<br/>pytest + saved results are current"]
```

- **Source data / Power Query / DAX / report pages**: live inside `Job Change Prediction – HR Analytics Dashboard.pbix`. `aug_train.csv` itself is not stored in the repo.
- **Verification**: `analysis/verify_kpis.py` recomputes the KPIs from the table embedded in the `.pbix` and writes `results/verified_kpis.json`.
- **Checks**: `tests/test_kpis.py` and `.github/workflows/ci.yml` (pytest, then a diff to confirm the saved results are current).

## 📊 Dataset

- **File:** `aug_train.csv`  
- **Key Columns:**
  - `enrollee_id` – Unique candidate ID  
  - `city`, `city_development_index`  
  - `gender`, `relevent_experience`, `enrolled_university`  
  - `education_level`, `major_discipline`  
  - `experience` (e.g., `<1`, `5`, `>20`)  
  - `company_size`, `company_type`  
  - `last_new_job` (e.g., `1`, `2`, `>4`, `never`)  
  - `training_hours`  
  - `target` – **0 = Will not change job, 1 = Will change job**

---

## 🧠 Dashboard Pages

### 1️⃣ Job Change Overview
High-level view for HR and management:
- Total Candidates, Job Switchers, Switch % (KPI cards)
- Donut chart: **Job Change Split (Will Change vs Will Not Change)**
- Experience vs job change patterns
- Slicers on this page: gender, education level, major discipline, company type (city and experience bins are on the Demographics page)

---

### 2️⃣ Demographics Analysis
Focus on candidate profiles:
- Education level vs job change
- Major discipline vs job change
- Gender-based job change comparison
- Enrolled university vs job change behavior

---

### 3️⃣ Employment & Training Insights
Focus on current employment and upskilling:
- Company size vs job change
- Company type vs job change
- Last new job vs switch %
- Training hours vs job change trends

---

### 4️⃣ City & Development Index
Location-based analysis:
- City-wise job change %  
- Relationship between **city_development_index** and **Switch %**
- City summary table (Total candidates, Job switchers, Switch %)

---

## 🧮 Key DAX Measures (Examples)

```DAX
Total Candidates =
COUNTROWS(aug_train)

Job Switchers =
CALCULATE([Total Candidates], aug_train[target] = 1)

Job Non-Switchers =
CALCULATE([Total Candidates], aug_train[target] = 0)

Switch % =
DIVIDE([Job Switchers], [Total Candidates])

Avg Training Hours =
AVERAGE(aug_train[training_hours])

Avg City Dev Index =
AVERAGE(aug_train[city_development_index])
```

---

## ✅ Verified numbers

Recomputed from the data stored inside the `.pbix` (no Power BI needed): `python analysis/verify_kpis.py`, results in `results/verified_kpis.json`, checked by `pytest` and CI. The dataset is the public HR job-change table `aug_train` (19,158 candidates).

| KPI | Value |
|---|---|
| Total candidates | 19,158 |
| Job switchers / non-switchers | 4,777 / 14,381 |
| Switch % | 24.93% |
| Average training hours | 65.37 |

What the data says (associations in one snapshot, not causes):

- **City development is the strongest signal.** Candidates from the least-developed quarter of cities (index 0.447 to 0.740) switch **49.8%** of the time; from the most developed quarter (0.920 to 0.949), **10.4%**. Correlation with the target is -0.34.
- **No relevant experience** switches 33.8% vs 21.5% with it; **full-time students** 38.1% vs 21.1% for non-enrolled.
- **Training hours barely matter** (correlation -0.02), so the "Training Hours vs Job Change" chart will look flat.
- **Missing company information is itself a signal.** 35.1% of rows have no company size or type (shown as "Unknown" after Power Query); they switch at **38.0%** against 17.9% for the rest. Read the company-size and company-type charts with that large "Unknown" bar in mind.
- The classes are imbalanced (about 25% switchers), so a model that predicts "won't switch" for everyone is 75% accurate; judge any prediction on this data by more than accuracy.
