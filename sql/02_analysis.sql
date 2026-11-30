-- 1. Hospital-level summary: discharge-weighted excess readmission ratio (ERR > 1 = worse than expected)
DROP VIEW IF EXISTS hospital_summary;
CREATE VIEW hospital_summary AS
SELECT r.facility_id, h.facility_name, h.city, h.state, h.hospital_type, h.hospital_ownership, h.overall_rating,
       SUM(r.discharges) AS total_discharges,
       ROUND(SUM(r.err * r.discharges) * 1.0 / SUM(r.discharges), 4) AS weighted_err,
       COUNT(DISTINCT r.measure_name) AS measures_reported
FROM readmit r JOIN hospitals h USING (facility_id)
GROUP BY r.facility_id;

-- 2. Worst 25 hospitals nationally with at least 500 discharges
SELECT * FROM hospital_summary WHERE total_discharges >= 500 ORDER BY weighted_err DESC LIMIT 25;

-- 3. State ranking by average weighted ERR
SELECT state, COUNT(*) AS hospitals, ROUND(AVG(weighted_err), 4) AS avg_err
FROM hospital_summary GROUP BY state HAVING hospitals >= 10 ORDER BY avg_err DESC;

-- 4. Ownership type comparison
SELECT hospital_ownership, COUNT(*) AS hospitals, ROUND(AVG(weighted_err), 4) AS avg_err
FROM hospital_summary GROUP BY hospital_ownership ORDER BY avg_err DESC;

-- 5. Condition (measure) comparison
SELECT measure_name, COUNT(*) AS hospitals, ROUND(AVG(err), 4) AS avg_err,
       ROUND(100.0 * SUM(CASE WHEN err > 1 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_above_expected
FROM readmit GROUP BY measure_name ORDER BY avg_err DESC;

-- 6. Massachusetts hospitals
SELECT facility_name, city, hospital_ownership, overall_rating, total_discharges, weighted_err
FROM hospital_summary WHERE state = 'MA' ORDER BY weighted_err DESC;
