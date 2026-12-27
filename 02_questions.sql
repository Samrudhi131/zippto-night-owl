-- Q1: Delivered orders after cleaning
SELECT count(*) AS delivered_orders FROM orders;

-- Q2: Net GMV (GMV - refunds) by city since launch
SELECT city, round(sum(gmv-refunded),2) AS net_gmv FROM orders WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;

-- Q3: Night share of orders since launch (%)
SELECT round(100.0*avg((daypart='Night')::INT),2) AS night_share_pct FROM orders WHERE since_launch;

-- Q4: AOV night vs day since launch
SELECT daypart, round(avg(gmv),2) AS aov FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;

-- Q5: On-time % since launch
SELECT daypart, round(100.0*avg(on_time::INT),2) AS on_time_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;

-- Q6: Contribution margin per order since launch (night carries all night store cost)
WITH o AS (
  SELECT daypart, count(*) n, sum(net_revenue-rider_cost-packaging_cost) cm FROM orders WHERE since_launch GROUP BY 1),
s AS (SELECT 2300.0*count(*) store_cost FROM store_nights)
SELECT daypart, round((cm - CASE WHEN daypart='Night' THEN store_cost ELSE 0 END)/n,2) AS cm_per_order
FROM o, s ORDER BY 1;

-- Q7: Night contribution margin per order by city (most negative first)
WITH o AS (
  SELECT city, count(*) n, sum(net_revenue-rider_cost-packaging_cost) cm
  FROM orders WHERE since_launch AND daypart='Night' GROUP BY 1),
s AS (SELECT city, 2300.0*count(*) store_cost FROM store_nights GROUP BY 1)
SELECT city, round((cm-store_cost)/n,2) AS night_cm_per_order FROM o JOIN s USING (city) ORDER BY 2;

-- Q8: Night repeat rate
SELECT round(100.0*avg((n>=2)::INT),2) AS night_repeat_pct, count(*) AS night_customers
FROM (SELECT customer_id, count(*) n FROM orders WHERE since_launch AND daypart='Night' GROUP BY 1);

-- Q9: Refund rate since launch
SELECT daypart, round(100.0*sum(refunded)/sum(gmv),3) AS refund_rate_pct FROM orders WHERE since_launch GROUP BY 1 ORDER BY 1;

-- Q10: Duplicate rows removed
SELECT (SELECT count(*) FROM typed) - (SELECT count(*) FROM dedup) AS duplicate_rows_removed;

-- Q11: Raw rows stamped in UTC
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';

-- Q12: Night orders per assigned user, by group, and % lift
WITH g AS (
  SELECT a.experiment_group, count(o.order_id)*1.0/count(DISTINCT a.customer_id) AS per_user
  FROM assignment a
  LEFT JOIN orders o ON o.customer_id=a.customer_id AND o.since_launch AND o.daypart='Night'
  GROUP BY 1)
SELECT round(max(per_user) FILTER (experiment_group='free_delivery'),4) AS free_delivery,
       round(max(per_user) FILTER (experiment_group='control'),4) AS control,
       round(100*(max(per_user) FILTER (experiment_group='free_delivery')
             / max(per_user) FILTER (experiment_group='control') - 1),2) AS lift_pct
FROM g;
