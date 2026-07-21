-- ============================================================
-- AI Cyber Threat Analytics — SQL Analysis Queries
-- Table assumed: login_activity (loaded from final_predictions_for_powerbi.csv)
-- ============================================================

-- 1. Total logins, successful, failed
SELECT
    COUNT(*)                                              AS total_logins,
    SUM(CASE WHEN Login_Status = 'Success' THEN 1 ELSE 0 END) AS successful_logins,
    SUM(CASE WHEN Login_Status = 'Failed'  THEN 1 ELSE 0 END) AS failed_logins
FROM login_activity;

-- 2. Country-wise attack counts (non-normal attack types)
SELECT
    Country,
    COUNT(*) AS attack_count
FROM login_activity
WHERE Attack_Type <> 'Normal'
GROUP BY Country
ORDER BY attack_count DESC;

-- 3. Device-wise attack counts
SELECT
    Device_Type,
    COUNT(*) AS attack_count
FROM login_activity
WHERE Attack_Type <> 'Normal'
GROUP BY Device_Type
ORDER BY attack_count DESC;

-- 4. Browser-wise attack counts
SELECT
    Browser,
    COUNT(*) AS attack_count
FROM login_activity
WHERE Attack_Type <> 'Normal'
GROUP BY Browser
ORDER BY attack_count DESC;

-- 5. Login hour distribution
SELECT
    Login_Hour,
    COUNT(*) AS login_count
FROM login_activity
GROUP BY Login_Hour
ORDER BY Login_Hour;

-- 6. Top 10 suspicious IP addresses by failed attempts
SELECT
    IP_Address,
    SUM(Failed_Attempts) AS total_failed_attempts,
    COUNT(*)              AS login_count
FROM login_activity
GROUP BY IP_Address
ORDER BY total_failed_attempts DESC
LIMIT 10;

-- 7. High-risk users (most High-risk logins)
SELECT
    User_ID,
    Username,
    COUNT(*) AS high_risk_logins
FROM login_activity
WHERE Risk_Level = 'High'
GROUP BY User_ID, Username
ORDER BY high_risk_logins DESC
LIMIT 15;

-- 8. Monthly attack trend
SELECT
    Month,
    COUNT(*) AS attack_count
FROM login_activity
WHERE Attack_Type <> 'Normal'
GROUP BY Month
ORDER BY MIN(Date);

-- 9. Attack success rate (attacks that resulted in a successful login)
SELECT
    ROUND(
        100.0 * SUM(CASE WHEN Attack_Type <> 'Normal' AND Login_Status = 'Success' THEN 1 ELSE 0 END)
        / NULLIF(SUM(CASE WHEN Attack_Type <> 'Normal' THEN 1 ELSE 0 END), 0)
    , 1) AS attack_success_rate_pct
FROM login_activity;

-- 10. Model accuracy check (predicted vs actual risk level match rate)
SELECT
    Prediction_Match,
    COUNT(*) AS row_count,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM login_activity
WHERE Is_Test_Row = 1
GROUP BY Prediction_Match;

-- 11. Users with repeated failed logins across multiple days (possible brute force targets)
SELECT
    User_ID,
    Username,
    COUNT(DISTINCT Date) AS days_with_failures,
    SUM(Failed_Attempts) AS total_failed_attempts
FROM login_activity
WHERE Login_Status = 'Failed'
GROUP BY User_ID, Username
HAVING COUNT(DISTINCT Date) > 1
ORDER BY total_failed_attempts DESC;
