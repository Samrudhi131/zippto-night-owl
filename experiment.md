# Experiment readout: free night delivery vs control

## Randomisation
- Assigned: 21,098 free delivery, 20,902 control. Sample-ratio test p = 0.339.
- City mix chi-square p = 0.492.

|                            | free delivery   | control   | difference   | 95% CI low   | 95% CI high   | lift %    | p        |
|:---------------------------|:----------------|:----------|:-------------|:-------------|:--------------|:----------|:---------|
| signup date (ordinal day)  | 7.396e+05       | 7.396e+05 | 2.952        | 0.7419       | 5.161         | 0.0003991 | 0.008847 |
| pre-launch orders per user | 3.408           | 3.414     | -0.006549    | -0.06483     | 0.05173       | -0.1918   | 0.8257   |
| pre-launch GMV per user    | 1962            | 1973      | -11.13       | -46.19       | 23.93         | -0.5642   | 0.5337   |

## Effects since launch (intention to treat)
|                                                         | free delivery   | control   | difference   | 95% CI low   | 95% CI high   | lift %   | p         |
|:--------------------------------------------------------|:----------------|:----------|:-------------|:-------------|:--------------|:---------|:----------|
| Night conversion (share with 1+ night order)            | 0.2153          | 0.2118    | 0.003531     | -0.004307    | 0.01137       | 1.668    | 0.3773    |
| Night orders per assigned user                          | 0.7467          | 0.6501    | 0.09658      | 0.06696      | 0.1262        | 14.85    | 1.661e-10 |
| Night orders per night user (not randomised comparison) | 3.469           | 3.07      | 0.3982       | 0.3291       | 0.4674        | 12.97    | 2.171e-29 |
| Night AOV (₹)                                           | 475.5           | 474.5     | 0.9932       | -4.207       | 6.193         | 0.2093   | 0.7081    |
| Variable margin per night order (₹)                     | 37.26           | 61.99     | -24.73       | -25.87       | -23.59        | -39.89   | 0         |
| Night variable margin per assigned user (₹)             | 27.82           | 40.3      | -12.48       | -14.16       | -10.8         | -30.96   | 5.503e-48 |
| Day orders per assigned user                            | 3.454           | 3.421     | 0.03263      | -0.02598     | 0.09124       | 0.9537   | 0.2752    |
| Total orders per assigned user                          | 4.201           | 4.071     | 0.1292       | 0.06353      | 0.1949        | 3.173    | 0.0001155 |
| Total variable margin per assigned user (₹)             | 364.4           | 371.8     | -7.465       | -13.77       | -1.158        | -2.008   | 0.02035   |

## Novelty check: weekly lift in night orders per assigned user
|   week |   treatment |   control |   lift_pct |      lo |      hi |
|-------:|------------:|----------:|-----------:|--------:|--------:|
|      1 |      0.1084 |    0.0794 |    36.5735 | 28.0161 | 45.1309 |
|      2 |      0.1003 |    0.0789 |    27.1882 | 18.8981 | 35.4783 |
|      3 |      0.0954 |    0.0851 |    12.0466 |  4.2907 | 19.8024 |
|      4 |      0.0904 |    0.079  |    14.4234 |  6.4706 | 22.3763 |
|      5 |      0.0883 |    0.0801 |    10.1906 |  2.313  | 18.0682 |
|      6 |      0.0917 |    0.0815 |    12.5093 |  4.6777 | 20.3409 |
|      7 |      0.088  |    0.0819 |     7.4668 | -0.3733 | 15.307  |
|      8 |      0.0842 |    0.0843 |    -0.0289 | -7.4975 |  7.4398 |

Difference in per-user weekly slope (free - control): -0.00337
(95% CI -0.00425 to -0.00250, p = 0.000).
