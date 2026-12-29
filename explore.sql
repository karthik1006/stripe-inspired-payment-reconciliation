SELECT
    COUNT(*) AS reporting_days,
    ROUND(SUM(expected) / 100.0, 2) AS expected_gbp,
    ROUND(SUM(raw) / 100.0, 2) AS raw_gbp,
    ROUND(SUM(corrected) / 100.0, 2) AS corrected_gbp,
    SUM(CASE WHEN variance != 0 THEN 1 ELSE 0 END)
        AS days_with_discrepancies,
    SUM(ABS(variance)) / 100.0 AS remaining_absolute_gap_gbp,
    (SELECT COUNT(*) FROM discrepancies) AS unmatched_objects
FROM daily;