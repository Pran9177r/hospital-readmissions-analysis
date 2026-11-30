-- Hospital readmissions project: cleaning and ranking queries (SQLite)
-- Sources: CMS Hospital Readmissions Reduction Program (HRRP) + Hospital General Information

DROP TABLE IF EXISTS readmit;
CREATE TABLE readmit AS
SELECT
  facility_id,
  facility_name,
  state,
  measure_name,
  CAST(NULLIF(number_of_discharges, 'N/A') AS INTEGER)          AS discharges,
  CAST(NULLIF(excess_readmission_ratio, 'N/A') AS REAL)         AS err,
  CAST(NULLIF(predicted_readmission_rate, 'N/A') AS REAL)       AS predicted_rate,
  CAST(NULLIF(expected_readmission_rate, 'N/A') AS REAL)        AS expected_rate,
  CAST(NULLIF(number_of_readmissions, 'N/A') AS INTEGER)        AS readmissions
FROM readmit_raw
WHERE excess_readmission_ratio NOT IN ('N/A', 'Too Few to Report', '');

DROP TABLE IF EXISTS hospitals;
CREATE TABLE hospitals AS
SELECT facility_id, facility_name, city_town AS city, state, hospital_type,
       hospital_ownership,
       CAST(NULLIF(hospital_overall_rating, 'Not Available') AS INTEGER) AS overall_rating
FROM hospitals_raw;

-- Data quality checks
SELECT 'rows_readmit' AS check_name, COUNT(*) AS n FROM readmit
UNION ALL SELECT 'hospitals_with_readmit', COUNT(DISTINCT facility_id) FROM readmit
UNION ALL SELECT 'readmit_missing_hospital_match',
  COUNT(DISTINCT r.facility_id) FROM readmit r LEFT JOIN hospitals h USING (facility_id) WHERE h.facility_id IS NULL;
