
# Cart2Insights – Decoding E-Commerce Performance

## Project Overview

Cart2Insights is an end-to-end e-commerce data analytics
project designed to transform raw transactional data into
actionable business insights using Python, PostgreSQL,
statistical analysis and interactive Streamlit dashboards.

The project analyzes sales, customers, sellers, products,
delivery performance and customer satisfaction.

## Project Objectives

- Analyze e-commerce sales and revenue trends.
- Understand customer purchasing behavior.
- Evaluate seller and product performance.
- Identify delivery delays and operational challenges.
- Analyze customer satisfaction and review scores.
- Perform statistical hypothesis testing.
- Develop an interactive business intelligence dashboard.
- Provide data-driven business recommendations.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data analysis and processing |
| Pandas | Data manipulation |
| NumPy | Numerical operations |
| Matplotlib | Data visualization |
| Seaborn | Statistical visualization |
| SciPy | Hypothesis testing |
| PostgreSQL | Relational database |
| pgAdmin 4 | Database management |
| SQLAlchemy | Python database integration |
| Streamlit | Interactive dashboard |
| Plotly | Interactive visualization |
| VS Code | Development environment |
| GitHub | Version control |

## Dataset Overview

The project uses nine interconnected e-commerce datasets.

| Dataset | Records |
|---|---:|
| Customers | 99,441 |
| Orders | 99,441 |
| Order Items | 112,650 |
| Payments | 103,886 |
| Products | 32,951 |
| Sellers | 3,095 |
| Reviews | 99,224 |
| Geolocation | 1,000,163 |
| Category Translation | 71 |
| Total | 1,550,922 |

## Project Methodology

1. Data collection and understanding
2. Data quality assessment
3. Data cleaning and preprocessing
4. Exploratory data analysis
5. Feature engineering
6. Statistical hypothesis testing
7. PostgreSQL database integration
8. SQL business analysis
9. Interactive dashboard development
10. Business insights and recommendations

## Key Performance Indicators

| KPI | Value |
|---|---:|
| Total Orders | 99,441 |
| Unique Customers | 96,096 |
| Total Sellers | 3,095 |
| Delivered Orders | 96,478 |
| Delivered Product Revenue | R$ 13,221,498.11 |
| Delivered Order Value Including Freight | R$ 15,419,773.75 |
| Average Delivered Order Value | R$ 159.83 |
| Average Review Score | 4.09 / 5 |
| Delivered Order Percentage | 97.02% |

Revenue represents delivered product sales excluding freight.
Average order value includes freight charges.

## Exploratory Data Analysis

The project investigates:

- Monthly revenue trends
- Order status distribution
- Customer geographic distribution
- Customer spending behavior
- Repeat purchasing behavior
- Payment method preferences
- Seller revenue distribution
- Product category performance
- Order cancellation patterns
- Delivery performance
- Customer review distribution

## Statistical Hypothesis Testing

### Independent Samples T-Test

Objective:
Determine whether customer review scores differ between
on-time and delayed orders.

Results:
- Average on-time review score: 4.29
- Average delayed review score: 2.57
- Statistically significant difference identified.

Business Insight:
Delivery performance is strongly associated with
customer satisfaction.

### One-Way ANOVA

Objective:
Determine whether average order values differ across
product categories.

Results:
- F-statistic: 151.9417
- Statistically significant difference identified.

Business Insight:
Product categories exhibit different spending patterns.

### Chi-Square Test of Independence

Objective:
Determine whether payment method is associated with
delivery outcome.

Results:
- Orders analyzed: 97,191
- Chi-Square statistic: 121.9047
- Degrees of freedom: 3
- P-value: 3.0005694585704274e-26
- Minimum expected frequency: 45.5
- Expected frequencies below 5: 0%
- Assumption validation: Passed
- Decision: Reject the null hypothesis

Undefined and multi-method payments were excluded.
Order statuses were grouped into Delivered and Not Delivered.

Business Insight:
Payment method and delivery outcome have a statistically
significant association. This does not establish causation.

## PostgreSQL Database

All nine datasets were imported into PostgreSQL.

Database integrity was established using:

- 8 primary key constraints
- 6 foreign key constraints
- Composite primary keys
- Surrogate primary key for reviews

SQL techniques include:

- SELECT and WHERE
- GROUP BY and ORDER BY
- HAVING
- Aggregate functions
- INNER JOIN and LEFT JOIN
- Subqueries
- Common Table Expressions
- Window functions
- CASE expressions

## Streamlit Dashboard

The interactive dashboard contains six sections:

### 1. Business Overview

- Business KPIs
- Monthly revenue trend
- Order status distribution

### 2. Sales Analysis

- Monthly sales trends
- Product category revenue
- Top-selling products
- Geographic sales performance

### 3. Customer Analysis

- Customer distribution
- Customer spending
- Repeat customer analysis
- Top customers

### 4. Seller and Product Analysis

- Top-performing sellers
- Seller revenue
- Product category performance
- Seller ratings using order-level review proxies

### 5. Delivery Analysis

- Average delivery duration
- On-time versus delayed orders
- Delivery performance by location
- Delivery delays versus review scores

### 6. Customer Experience

- Review score distribution
- Category-wise customer ratings
- Delivery performance versus customer satisfaction

## Key Business Insights

- Approximately 97% of orders were delivered.
- The Southeast region accounts for approximately
  68.65% of customer records.
- Credit cards are the dominant payment method.
- Seller revenue is highly right-skewed.
- Delayed orders receive substantially lower review scores.
- Product categories exhibit different order values.
- Voucher orders have a higher non-delivery rate among
  orders with a single defined payment method.

## Business Recommendations

1. Improve logistics performance in slower regions.
2. Monitor delivery delays using operational KPIs.
3. Introduce customer retention and loyalty programs.
4. Investigate poorly rated product categories.
5. Support underperforming sellers.
6. Investigate payment-related non-delivery patterns.
7. Improve product category translation coverage.
8. Monitor customer satisfaction continuously.

## Data Quality and Limitations

- Review IDs are not unique, so a surrogate primary key
  was introduced to preserve all review records.
- 623 product records lack matching category translations.
- Geolocation ZIP prefixes are not unique.
- Timestamp anomalies were identified during analysis.
- Delivery dashboard classifications use calendar dates.
- Earlier statistical analysis may use different delivery
  eligibility and timestamp definitions.
- Seller ratings are estimated from order-level reviews.
- Statistical associations do not establish causation.
- Non-delivered orders may include orders still in progress.

## Project Structure

    Car2Insight/
    |
    |-- data/
    |-- notebook/
    |-- reports/
    |-- sql/
    |-- streamlit/
    |   |-- app.py
    |   |-- database.py
    |   |-- statistical_analysis.py
    |
    |-- .env
    |-- .gitignore
    |-- requirements.txt
    |-- README.md

## Installation and Setup

### 1. Create a virtual environment

    python -m venv .venv

### 2. Activate the virtual environment (Windows)

    .venv\Scripts\Activate.ps1

### 3. Install dependencies

    python -m pip install -r requirements.txt

### 4. Configure PostgreSQL

Create a PostgreSQL database named car2insight.
Create the required tables and import the nine datasets.

### 5. Configure environment variables

Create a local .env file containing:

    DB_HOST=localhost
    DB_PORT=5432
    DB_NAME=car2insight
    DB_USER=postgres
    DB_PASSWORD=your_password

Never commit actual database credentials to GitHub.

### 6. Test the database connection

    python streamlit/database.py

### 7. Run statistical analysis

    python streamlit/statistical_analysis.py

### 8. Launch the dashboard

    python -m streamlit run streamlit/app.py

Open http://localhost:8501 in your browser.

## Conclusion

Cart2Insights demonstrates an end-to-end data analytics
workflow integrating data preprocessing, exploratory
analysis, statistical testing, relational databases and
interactive business intelligence dashboards.

The project transforms e-commerce data into meaningful
insights that support operational improvement, customer
retention and informed business decision-making.

## Author

Kaushik

Data Analytics Project – Cart2Insights
