**English** | [Русский](README.ru.md)

# Olist E-Commerce: Customer Retention & RFM Analysis

End-to-end analysis of a Brazilian e-commerce marketplace (Olist) using **MySQL** and **Python**.
The goal is to understand where revenue comes from, who the customers are, and why growth stalled.

**Key finding:** 97% of customers bought only once. Revenue growth is driven by new customers, and almost none of them come back.

---

## Business questions

1. How did revenue and order volume change over time?
2. Which product categories drive revenue?
3. How are customers distributed by recency, frequency and spend (RFM)?
4. How many customers return after their first purchase, and when?
5. Do repeat customers place bigger orders than one-time customers?

## Data

- **Source:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Kaggle). Check the license on the dataset page before reusing the data.
- **Size:** about 99k orders and 93k unique customers, 2016-2018.
- **Tables used (8):** `customers`, `orders`, `order_items`, `order_payments`, `order_reviews`, `products`, `sellers`, `category_translation`. The geolocation table was not needed.

## Tools

| Area | Tools |
|---|---|
| Database | MySQL 8, MySQL Workbench |
| SQL techniques | JOINs, CTEs, window functions (`LAG`, `NTILE`, `SUM() OVER`), `CASE` segmentation, cohort logic |
| Python | pandas, SQLAlchemy, matplotlib, seaborn, SciPy |

## Project structure

```
.
├── sql/        # numbered SQL scripts, in order of execution
├── python/     # EDA and analysis scripts
├── images/     # charts used in this README
└── README.md
```

| File | What it does |
|---|---|
| `sql/01_schema_and_load.sql` | Creates the database and tables, loads the CSV files |
| `sql/02_indexes_and_checks.sql` | Adds indexes and checks row counts |
| `sql/04_monthly_revenue.sql` | Monthly revenue, orders, average order value, month-over-month growth |
| `sql/05_top_categories.sql` | Revenue by product category |
| `sql/06_rfm.sql` | Builds the `rfm` table (recency, frequency, monetary) |
| `sql/07_rfm_segments.sql` | Customer segmentation |
| `sql/08_cohorts.sql` | Monthly retention by cohort |
| `python/01_eda.py` | Data quality checks, outliers, distributions |
| `python/02_analysis.py` | Charts, retention heatmap, Mann-Whitney test |

## Methodology notes

- Only orders with status `delivered` are analyzed.
- **Revenue** is the sum of item prices and excludes freight.
- Customers are identified by `customer_unique_id`. The `customer_id` field changes with every order, so it cannot be used to find repeat buyers.
- Recency is measured against the latest order date in the dataset, not today's date.
- Monthly trends use January 2017 - August 2018. Earlier and later months have incomplete data.

---

## Findings

### 1. Revenue grew fast in 2017, then flattened

![Monthly revenue](images/monthly_revenue.png)

- Revenue rose from about 112k in January 2017 to about 648k in October 2017.
- **November 2017 was the peak:** about 988k and 7,289 orders, +52.4% versus October (Black Friday). December fell by 26.5%.
- In 2018 revenue stayed on a plateau of roughly 830k-980k per month. Growth stopped after the November 2017 peak.

### 2. Revenue is spread across many categories

| Category | Orders | Revenue | Share | Avg. price |
|---|---|---|---|---|
| health_beauty | 8,647 | 1,233,132 | 9.3% | 130.28 |
| watches_gifts | 5,495 | 1,166,177 | 8.8% | 199.04 |
| bed_bath_table | 9,272 | 1,023,435 | 7.7% | 93.44 |
| sports_leisure | 7,530 | 954,853 | 7.2% | 113.25 |
| computers_accessories | 6,530 | 888,725 | 6.7% | 116.26 |

The top 5 categories bring about 40% of revenue, so the business does not depend on one category. `bed_bath_table` wins on volume at a low price, while `watches_gifts` earns almost as much from far fewer orders.

### 3. 97% of customers bought only once

| Orders per customer | Customers | Share |
|---|---|---|
| 1 | 90,557 | 97.0% |
| 2 | 2,573 | 2.8% |
| 3 | 181 | 0.2% |
| 4 or more | 37 | < 0.1% |

### 4. RFM segmentation

Because almost everyone has frequency = 1, the usual 5-quantile frequency score does not work. Recency and monetary were split into quartiles with `NTILE(4)`, and frequency was used as a repeat / non-repeat flag.

| Segment | Customers | Customers % | Revenue % | Avg. spend | Avg. recency (days) |
|---|---|---|---|---|---|
| Repeat - active | 1,543 | 1.7% | 3.1% | 264.28 | 161 |
| Repeat - lapsed | 1,258 | 1.3% | 2.4% | 254.87 | 401 |
| New - high value | 22,288 | 23.9% | 39.0% | 231.63 | 161 |
| New - low value | 22,847 | 24.5% | 8.1% | 47.02 | 160 |
| At risk - high value | 22,047 | 23.6% | 39.0% | 233.71 | 413 |
| Lost - low value | 23,375 | 25.0% | ~8% | - | - |

![RFM segments](images/rfm_segments.png)

- Two "high value" segments make up about 47% of customers but **78% of revenue**.
- Repeat customers are only about 3% of the base and bring about 5.5% of revenue.
- "At risk - high value" customers spent a lot and have not returned for about 413 days on average. Many are probably already lost.
- "New - high value" customers are still recent (about 161 days), which makes them the most realistic group to win back.

### 5. Retention is below 1% in every month

![Cohort retention](images/cohort_retention.png)

- In every cohort from January 2017 to February 2018, less than 1% of customers return in any single month (range 0.09%-0.72%).
- The best first-month returns come from the August-October 2017 cohorts (0.69%-0.72%).
- The November 2017 (Black Friday) cohort starts at 0.57% but drops to 0.11% by month 6, the lowest value on the map. A possible explanation is that promotion-driven buyers are less loyal. The data does not prove this.
- Individual cells are noisy because the absolute numbers of returning customers are small. The overall level matters more than any single cell.

### 6. Repeat customers do not place bigger orders

Average order value per customer (`monetary / frequency`) was compared with a Mann-Whitney U test. A non-parametric test was chosen because spend is strongly right-skewed (median 89.73, mean 141.62, 8.3% of customers above the IQR upper bound of 315).

| Group | Customers | Median order value |
|---|---|---|
| Repeat customers | 2,801 | 89.33 |
| One-time customers | 90,557 | 86.96 |

- U = 132,031,806, p-value = 0.0002
- Probability that a random repeat customer has a larger order value than a random one-time customer: **52.1%** (50% means no difference).

The difference is statistically significant only because the sample is large. In practice it is negligible: repeat customers are not bigger spenders per order.

---

## Recommendations

1. **Focus on retention instead of only acquisition.** With 97% one-time buyers, even a small improvement in repeat rate has a large effect on revenue.
2. **Win back recent high-value customers first.** The "New - high value" segment (about 22k customers, 161 days since the last order) is still warm. A reactivation campaign should target it before the customers drift into "At risk".
3. **Check the quality of promotion traffic.** The Black Friday cohort returns less than neighbouring cohorts. Compare retention by acquisition channel before spending more on large sales.
4. **Test, don't assume.** Run an A/B test of reactivation offers (for example a discount or free shipping on the second order) and measure the repeat rate.

## Limitations

- No marketing or channel data, so the reasons for low retention are hypotheses, not proven causes.
- The dataset covers a marketplace with many sellers, so customers may repeat-buy from the same seller without Olist's involvement being visible.
- The last months of the data are incomplete, which is why cohorts were limited to January 2017 - February 2018 with a 6-month window.
- Segment thresholds (quartiles) are a modelling choice. Different cut-offs would change segment sizes.

## How to reproduce

1. Download the dataset from Kaggle and unzip the CSV files.
2. Run the SQL scripts from `sql/` **one statement at a time** (in MySQL Workbench use `Ctrl+Enter`). Do not run `01_schema_and_load.sql` as a whole script. Update the file paths in the `LOAD DATA LOCAL INFILE` commands. `local_infile` must be enabled.
3. Install Python packages:
   ```bash
   pip install pandas sqlalchemy pymysql cryptography matplotlib seaborn scipy
   ```
4. Set your MySQL password as an environment variable:
   ```bash
   # Windows PowerShell
   $env:MYSQL_PASSWORD = "your_password"
   ```
5. Run `python/01_eda.py` and `python/02_analysis.py`.

## Next steps

- Power BI dashboard (overview, customers and segments, retention).
- Analysis of delivery delays and review scores and their effect on repeat purchases.
