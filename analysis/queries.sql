-- MealMate Business & Performance SQL Queries

-- 1. Create a reusable VIEW for Delivery Partner Performance & Bonus
CREATE VIEW IF NOT EXISTS vw_partner_performance AS
SELECT
    dp.partner_id,
    dp.name AS partner_name,
    dp.partner_type,
    COUNT(d.delivery_id) AS total_deliveries,
    COALESCE(SUM(d.is_on_time), 0) AS on_time_deliveries,
    ROUND(
        CASE WHEN COUNT(d.delivery_id) > 0
             THEN (SUM(d.is_on_time) * 100.0) / COUNT(d.delivery_id)
             ELSE 0.0
        END, 2
    ) AS on_time_percentage,
    ROUND(COALESCE(AVG(d.delay_minutes), 0.0), 2) AS avg_delay_minutes
FROM DeliveryPartner dp
LEFT JOIN Delivery d ON dp.partner_id = d.partner_id
GROUP BY dp.partner_id, dp.name, dp.partner_type;

-- 2. Main Business Question (CTE + RANK Window Function + Bonus Policy):
-- "Which delivery partners have the best on-time record, and what bonus should each earn?"
WITH PartnerStats AS (
    SELECT
        partner_id,
        partner_name,
        partner_type,
        total_deliveries,
        on_time_deliveries,
        on_time_percentage
    FROM vw_partner_performance
    WHERE total_deliveries > 0
)
SELECT
    RANK() OVER (ORDER BY on_time_percentage DESC, total_deliveries DESC) AS performance_rank,
    partner_id,
    partner_name,
    partner_type,
    total_deliveries,
    on_time_deliveries,
    on_time_percentage,
    CASE
        WHEN on_time_percentage >= 95.0 THEN 2000.0
        WHEN on_time_percentage >= 90.0 THEN 1000.0
        WHEN on_time_percentage >= 80.0 THEN 500.0
        ELSE 0.0
    END AS earned_bonus_inr
FROM PartnerStats
ORDER BY performance_rank;

-- 3. Restaurant-wise Sales Report (INNER JOIN + GROUP BY)
SELECT
    r.restaurant_id,
    r.name AS restaurant_name,
    r.cuisine_type,
    COUNT(o.order_id) AS total_orders,
    ROUND(SUM(o.total_amount), 2) AS total_revenue,
    ROUND(AVG(o.total_amount), 2) AS avg_order_value
FROM Orders o
INNER JOIN Restaurant r ON o.restaurant_id = r.restaurant_id
GROUP BY r.restaurant_id, r.name, r.cuisine_type
ORDER BY total_revenue DESC;

-- 4. Daily Revenue with Running Total (Window Function)
WITH DailySales AS (
    SELECT
        substr(order_date, 1, 10) AS order_day,
        ROUND(SUM(total_amount), 2) AS daily_revenue
    FROM Orders
    GROUP BY substr(order_date, 1, 10)
)
SELECT
    order_day,
    daily_revenue,
    ROUND(SUM(daily_revenue) OVER (ORDER BY order_day), 2) AS running_total_revenue
FROM DailySales
ORDER BY order_day;

-- 5. Weather vs Delivery Delay Analysis (LEFT JOIN)
SELECT
    COALESCE(w.weather_condition, 'Unknown') AS weather_condition,
    COUNT(d.delivery_id) AS deliveries,
    ROUND(AVG(d.delay_minutes), 2) AS avg_delay_minutes
FROM Delivery d
LEFT JOIN Weather w ON d.weather_id = w.weather_id
GROUP BY COALESCE(w.weather_condition, 'Unknown')
ORDER BY avg_delay_minutes DESC;

-- 6. Index for Query Optimization
CREATE INDEX IF NOT EXISTS idx_delivery_partner_ontime
ON Delivery(partner_id, is_on_time);

CREATE INDEX IF NOT EXISTS idx_orders_restaurant_date
ON Orders(restaurant_id, order_date);
