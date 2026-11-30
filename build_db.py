"""Load CMS CSVs into SQLite, run cleaning SQL, and export tidy tables for the dashboard."""
import re, sqlite3, sys, pandas as pd

HRRP = "data/hrrp.csv"            # CMS Hospital Readmissions Reduction Program
HOSP = "data/hospital_info.csv"   # CMS Hospital General Information

def norm(cols):
    return [re.sub(r"[^a-z0-9]+", "_", c.strip().lower()).strip("_") for c in cols]

def main():
    r = pd.read_csv(HRRP, dtype=str); r.columns = norm(r.columns)
    h = pd.read_csv(HOSP, dtype=str); h.columns = norm(h.columns)
    con = sqlite3.connect("out/readmissions.db")
    r.to_sql("readmit_raw", con, if_exists="replace", index=False)
    h.to_sql("hospitals_raw", con, if_exists="replace", index=False)
    con.executescript(open("sql/01_clean.sql").read())
    con.executescript("DROP VIEW IF EXISTS hospital_summary;")
    # run view definition (first statement block of 02) then export
    sql2 = open("sql/02_analysis.sql").read()
    con.executescript(sql2.split("-- 2.")[0])
    pd.read_sql("SELECT * FROM hospital_summary", con).to_csv("out/hospital_summary.csv", index=False)
    pd.read_sql("SELECT * FROM readmit", con).to_csv("out/readmit_clean.csv", index=False)
    print("Hospitals:", pd.read_sql("SELECT COUNT(*) n FROM hospital_summary", con).n[0])
    con.close()

if __name__ == "__main__":
    main()
