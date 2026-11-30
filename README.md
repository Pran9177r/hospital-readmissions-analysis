# Hospital Readmissions Analysis (CMS HRRP, FY2026)

Which U.S. hospitals readmit more patients than expected, and what do they have in common?

**Stack:** SQL (SQLite), Python (pandas, scikit-learn)
**Data:** CMS Hospital Readmissions Reduction Program (9n3s-kdb3) + Hospital General Information (xubh-q36u), from data.cms.gov

## Key findings
- 2,461 hospitals analyzed; 55% have a discharge-weighted Excess Readmission Ratio (ERR) above 1.00 (worse than expected).
- CMS star rating tracks readmissions: 1-star hospitals average ERR 1.055 vs 0.962 for 5-star (correlation -0.43).
- Massachusetts ranks #2 of states with 10+ hospitals (avg ERR 1.036), behind only New Jersey.
- Proprietary hospitals average 1.023 vs 1.002 for private non-profits.
- Gaps between conditions are small (all about 1.00-1.004): variation is between hospitals, not diseases.

## Setup and reproduce
1. Create and activate a virtual environment, then install the packages:
   ```
   python3 -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Download the two CSVs from data.cms.gov into a `data/` folder as `hrrp.csv` and `hospital_info.csv`, and create an empty `out/` folder.
3. Run `python3 build_db.py` to create `out/readmissions.db` and export tidy CSVs.
4. Run `python3 model.py` to train the predictive models.
5. `sql/02_analysis.sql` holds the ranking queries.

## Files
`sql/01_clean.sql` cleaning and data-quality checks, `sql/02_analysis.sql` analysis queries, `build_db.py` pipeline, `model.py` predictive model, `requirements.txt` package list.

Limitations: ratios for small hospitals are noisy; findings are descriptive, not causal.

## Project 2: predictive model (`model.py`)
Random forest and logistic regression predicting whether a hospital's ERR > 1 (2,461 hospitals). Held-out AUC 0.71 (RF) / 0.69 (LR). Star rating and READM counts excluded to avoid leakage. Top signals: hospital size, case mix, ownership, state.
