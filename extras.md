# Robustness, scenarios and bonus analyses

## Regression adjustment
Adjusted difference in night orders per user: 0.0969 (95% CI 0.0673 to 0.1265).

## Night P&L scenarios (₹ per week, last 4 weeks)
The fee-for-all columns scale the control group's demand to all assigned users. The 2-store column is hypothetical: it assumes no night demand is lost when two stores per city close.

| city      |   current_pnl_wk |   fee_all_orders_per_store_night |   fee_all_pnl_wk |   breakeven_orders_per_store_night |   fee_all_2_stores_full_retention_pnl_wk |
|:----------|-----------------:|---------------------------------:|-----------------:|-----------------------------------:|-----------------------------------------:|
| Bengaluru |          -5188.7 |                             42.8 |           8173.6 |                               38   |                                  40373.6 |
| Mumbai    |          -9796.5 |                             37.3 |           2233.4 |                               36.1 |                                  34433.4 |
| Gurugram  |         -33648.1 |                             21.1 |         -28095   |                               37.5 |                                   4105   |
| Hyderabad |         -32959.7 |                             21.7 |         -25481.2 |                               35.9 |                                   6718.8 |
| TOTAL     |         -81593   |                            nan   |         -43169.2 |                              nan   |                                  85630.8 |

## Do night users order more by day? (day orders per user per week)
| g             |   pre_day_per_week |   post_day_per_week |   change |
|:--------------|-------------------:|--------------------:|---------:|
| night adopter |             0.4317 |              0.4299 |  -0.0019 |
| non-adopter   |             0.4249 |              0.4297 |   0.0048 |

Adopters chose themselves, so this is correlation, not proof of a causal halo.

## 4-week night demand forecast (orders)
From 2026-11-23. Method: city x weekday average of the last 28 days. 14-day holdout: WAPE 7.9%, bias +2.2%.

|   forecast week |   Bengaluru |   Gurugram |   Hyderabad |   Mumbai |
|----------------:|------------:|-----------:|------------:|---------:|
|               1 |        1211 |        642 |         613 |     1104 |
|               2 |        1211 |        642 |         613 |     1104 |
|               3 |        1211 |        642 |         613 |     1104 |
|               4 |        1211 |        642 |         613 |     1104 |
