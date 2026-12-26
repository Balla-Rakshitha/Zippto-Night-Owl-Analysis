
-- ZIPPTO NIGHT OWL ANALYSIS
-- SQL analysis using cleaned delivered orders
-- Night period: 00:00 to 03:59 IST

-- 1. Total delivered orders
SELECT
    COUNT(*) AS total_delivered_orders
FROM cleaned_delivered_orders;

-- 2. Delivered orders by city
SELECT
    city,
    COUNT(*) AS delivered_orders
FROM cleaned_delivered_orders
GROUP BY city
ORDER BY delivered_orders DESC;

-- 3. Net GMV by city since launch
SELECT
    city,
    ROUND(SUM(gmv - discount), 2) AS net_gmv
FROM cleaned_delivered_orders
WHERE since_launch = TRUE
GROUP BY city
ORDER BY net_gmv DESC;

-- 4. Day vs Night order share since launch
SELECT
    time_period,
    COUNT(*) AS total_orders,
    ROUND(
        COUNT(*) * 100.0 /
        SUM(COUNT(*)) OVER (), 2
    ) AS order_share_percentage
FROM cleaned_delivered_orders
WHERE since_launch = TRUE
GROUP BY time_period;

-- 5. Average order value by time period
SELECT
    time_period,
    ROUND(AVG(gmv), 2) AS average_order_value
FROM cleaned_delivered_orders
WHERE since_launch = TRUE
GROUP BY time_period;

-- 6. On-time delivery percentage
SELECT
    time_period,
    ROUND(
        SUM(
            CASE
                WHEN delivered_minutes <= promised_minutes THEN 1
                ELSE 0
            END
        ) * 100.0 / COUNT(*), 2
    ) AS on_time_percentage
FROM cleaned_delivered_orders
WHERE since_launch = TRUE
GROUP BY time_period;

-- 7. Night orders by city
SELECT
    city,
    COUNT(*) AS night_orders,
    ROUND(AVG(gmv), 2) AS average_night_order_value
FROM cleaned_delivered_orders
WHERE since_launch = TRUE
  AND time_period = 'Night'
GROUP BY city
ORDER BY night_orders DESC;

-- 8. Night repeat customers
SELECT
    COUNT(*) AS night_customers,
    SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END)
        AS repeat_night_customers,
    ROUND(
        SUM(CASE WHEN order_count >= 2 THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    ) AS night_repeat_rate
FROM (
    SELECT
        customer_id,
        COUNT(*) AS order_count
    FROM cleaned_delivered_orders
    WHERE since_launch = TRUE
      AND time_period = 'Night'
    GROUP BY customer_id
) AS customer_orders;
