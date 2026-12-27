-- DuckDB. Run from repo root via: python run_analysis.py
CREATE OR REPLACE TABLE raw AS
SELECT * FROM read_csv('data/orders.csv.gz', header=true, all_varchar=true);

CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv_auto('data/stores.csv');
CREATE OR REPLACE TABLE rider_cost AS SELECT * FROM read_csv_auto('data/cost_rider_by_hour.csv');
CREATE OR REPLACE TABLE assignment AS SELECT * FROM read_csv_auto('data/experiment_assignment.csv');
CREATE OR REPLACE TABLE customers AS SELECT * FROM read_csv_auto('data/customers.csv');

-- 1. Types, timezone (rows ending in Z are UTC: add 5h30m) and city spellings
CREATE OR REPLACE TABLE typed AS
SELECT order_id, customer_id, store_id, rider_id,
  CASE lower(trim(city))
    WHEN 'mumbai' THEN 'Mumbai' WHEN 'bombay' THEN 'Mumbai'
    WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
    WHEN 'gurugram' THEN 'Gurugram' WHEN 'gurgaon' THEN 'Gurugram'
    WHEN 'hyderabad' THEN 'Hyderabad' WHEN 'hyd' THEN 'Hyderabad' END AS city,
  replace(rtrim(created_at,'Z'),'T',' ')::TIMESTAMP
    + CASE WHEN created_at LIKE '%Z' THEN INTERVAL 330 MINUTE ELSE INTERVAL 0 MINUTE END AS ts_ist,
  status,
  gmv::DOUBLE gmv, discount::DOUBLE discount, delivery_fee::DOUBLE delivery_fee, promo_code,
  promised_minutes::INT promised_minutes, delivered_minutes::DOUBLE delivered_minutes,
  lower(is_test)='true' AS is_test
FROM raw;

-- 2. One row per (order_id, status). Copies are identical once time and city are normalised.
CREATE OR REPLACE TABLE dedup AS
SELECT * FROM typed
QUALIFY row_number() OVER (PARTITION BY order_id, status ORDER BY ts_ist) = 1;

-- 3. Remove test orders
CREATE OR REPLACE TABLE clean AS SELECT * FROM dedup WHERE NOT is_test;

-- 4. Refund rows (order_id suffix -R) rolled up onto the parent order
CREATE OR REPLACE TABLE refunds AS
SELECT regexp_replace(order_id,'-R$','') AS order_id, -sum(gmv) AS refunded
FROM clean WHERE status='REFUNDED' GROUP BY 1;

-- 5. Fact table: one row per delivered order
CREATE OR REPLACE TABLE orders AS
SELECT c.order_id, c.customer_id, c.store_id, c.city, c.ts_ist,
  hour(c.ts_ist) AS hr,
  CASE WHEN hour(c.ts_ist) < 4 THEN 'Night' ELSE 'Day' END AS daypart,
  c.ts_ist >= TIMESTAMP '2026-09-28' AS since_launch,
  date_trunc('week', c.ts_ist)::DATE AS week,
  c.gmv, c.discount, c.delivery_fee, coalesce(r.refunded,0) AS refunded,
  c.delivered_minutes <= c.promised_minutes AS on_time,
  0.22::DOUBLE*(c.gmv-c.discount) + c.delivery_fee AS net_revenue,
  rc.rider_cost_per_order AS rider_cost, 7.0::DOUBLE AS packaging_cost,
  a.experiment_group
FROM clean c
LEFT JOIN refunds r USING (order_id)
JOIN rider_cost rc ON rc.hour = hour(c.ts_ist)
LEFT JOIN assignment a USING (customer_id)
WHERE c.status='DELIVERED';

-- 6. Night store cost: every night-enabled store, every night since launch, orders or not
CREATE OR REPLACE TABLE store_nights AS
SELECT s.store_id, s.city, d.night::DATE AS night
FROM stores s
CROSS JOIN range(TIMESTAMP '2026-09-28',
                 (SELECT max(ts_ist)::DATE + 1 FROM orders)::TIMESTAMP,
                 INTERVAL 1 DAY) d(night)
WHERE s.night_enabled;
