# Customer & Sales Analysis | SQL, Python

This project analyzes a simulated e-commerce dataset with SQL and Python. I used the same data in pandas and SQLite to clean the raw files, calculate sales metrics, compare customer groups, analyze a purchase funnel, and evaluate a simple checkout A/B test.

> **Data note:** All data in this repository is synthetic. It was created for this project and does not contain real company or customer data.

## Questions

- What are total revenue, total orders, and average order value (AOV)?
- How does revenue change by month?
- Which devices, acquisition channels, countries, and product categories contribute the most revenue?
- How much revenue comes from first orders compared with later orders?
- Where is the largest drop-off in the purchase funnel?
- Does funnel performance differ by device?
- Did the treatment version in the checkout experiment improve conversion?

## Data

The analysis starts with four CSV files:

| File | Description | Raw rows |
|---|---|---:|
| `users.csv` | signup date and customer attributes | 3,012 |
| `events.csv` | product view, cart, checkout, and purchase events | 8,361 |
| `orders.csv` | order-level transaction data | 1,321 |
| `experiments.csv` | checkout experiment group and conversion outcome | 1,806 |

The raw files include a few data-quality problems that need to be cleaned before analysis:

- missing values
- duplicate rows
- inconsistent category labels
- invalid quantities and prices
- incorrect revenue values
- invalid event labels

After cleaning, the analysis uses 3,000 users, 8,337 events, 1,300 orders, and 1,800 experiment users.

## Tools

- Python
- pandas
- NumPy
- matplotlib
- SQLite
- SQL
- Jupyter Notebook

## Cleaning

The notebook:

1. Reads the four raw CSV files.
2. Checks missing values and duplicates.
3. Standardizes category labels.
4. Converts date and numeric columns.
5. Removes duplicate IDs and invalid required values.
6. Fills missing country values with `Unknown`.
7. Recalculates revenue from quantity and price.
8. Saves cleaned CSV files and writes the cleaned tables to `data/analytics.db`.

Order revenue is recalculated as:

```python
revenue = quantity * price
```

## SQL analysis

The SQL queries use:

- `SELECT`, `WHERE`, `GROUP BY`, `HAVING`, `ORDER BY`
- `COUNT`, `SUM`, `AVG`
- `CASE WHEN`
- `INNER JOIN`, `LEFT JOIN`
- CTEs
- `ROW_NUMBER()` with `PARTITION BY`

`ROW_NUMBER()` is used to order each customer's purchases and separate first orders from later orders.

## Results

### Sales

- **Total revenue:** $188,462.26
- **Orders:** 1,300
- **AOV:** $144.97

Electronics had the highest category revenue at **$93,797.56**, followed by Home at **$45,885.68**.

### New vs. returning orders

- First orders: **1,074 orders**, $159,493.36 revenue
- Later orders: **226 orders**, $28,968.90 revenue
- Repeat purchase rate among customers who placed an order: **21.04%**

### Funnel

| Step | Users |
|---|---:|
| View product | 2,992 |
| Add to cart | 1,997 |
| Checkout | 1,333 |
| Purchase | 1,079 |

Overall product-view-to-purchase conversion was **36.06%**.

The largest device difference was between cart and checkout:

| Device | Cart → Checkout | Overall Conversion |
|---|---:|---:|
| Desktop | 79.44% | 43.80% |
| Tablet | 75.35% | 35.81% |
| Mobile | 57.72% | 31.18% |

Mobile users reached the cart but moved into checkout at a lower rate than desktop and tablet users. The dataset does not show the exact reason, so I would next check mobile checkout steps such as form completion, page performance, and payment errors.

![Cart-to-checkout conversion by device](outputs/charts/cart_to_checkout_by_device.png)

### A/B test

The simulated experiment compares the original checkout (`control`) with a simplified checkout (`treatment`). The metric is conversion rate.

| Group | Sample Size | Conversion Rate |
|---|---:|---:|
| Control | 897 | 48.83% |
| Treatment | 903 | 52.82% |

- **Absolute lift:** +3.99 percentage points
- **Relative lift:** +8.18%
- **95% confidence interval:** -0.62 to +8.61 percentage points
- **p-value:** 0.090

The treatment group had a higher observed conversion rate, but the result was not statistically significant at the 5% level. I would continue the experiment or collect more data before making a launch decision.

![A/B test conversion](outputs/charts/ab_test_conversion.png)

### Monthly revenue

![Monthly revenue](outputs/charts/monthly_revenue.png)

## Project structure

```text
customer-sales-analysis/
├── data/
│   ├── users.csv
│   ├── events.csv
│   ├── orders.csv
│   ├── experiments.csv
│   ├── analytics.db
│   └── cleaned/
│       ├── users_clean.csv
│       ├── events_clean.csv
│       ├── orders_clean.csv
│       └── experiments_clean.csv
├── sql/
│   ├── 01_kpi_analysis.sql
│   ├── 02_segmentation.sql
│   ├── 03_customer_analysis.sql
│   └── 04_funnel_analysis.sql
├── notebooks/
│   └── customer_sales_analysis.ipynb
├── outputs/
│   ├── charts/
│   └── summary_tables/
├── scripts/
│   └── generate_data.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Run the project

Install the required packages:

```bash
pip install -r requirements.txt
```

Start the notebook:

```bash
jupyter notebook notebooks/customer_sales_analysis.ipynb
```

Run the notebook from top to bottom. It cleans the raw files, rebuilds the SQLite database, runs the Python analysis, saves summary tables, and creates the charts.

The raw data is already included. To regenerate the simulated CSV files from the fixed random seed:

```bash
python scripts/generate_data.py
```

Then rerun the notebook.

## Limitations

- The dataset is simulated, so the results do not describe a real business.
- Revenue is not the same as profit. Costs, returns, discounts, and marketing spend are not included.
- The funnel is user-level. It checks whether a user completed each step at least once, rather than reconstructing ordered session-level paths.
- The A/B test is a basic two-proportion test. A real experiment would also require checks for tracking quality, sample balance, and other guardrail metrics.
