
import streamlit as st
import pandas as pd
import plotly.express as px
from database import run_query

# PAGE CONFIGURATION
st.set_page_config(
    page_title="Cart2Insights",
    page_icon="📊",
    layout="wide"
)

@st.cache_data(ttl=600)
def query(sql):
    return run_query(sql)

def money(value):
    return f"R$ {value:,.2f}"

def show_table(df, name):
    st.dataframe(df, use_container_width=True)
    st.download_button(
        "Download CSV",
        df.to_csv(index=False),
        file_name=f"{name}.csv",
        mime="text/csv",
        key=name
    )

# SIDEBAR
st.sidebar.title("Cart2Insights")
st.sidebar.caption("Decoding E-Commerce Performance")

page = st.sidebar.radio(
    "Navigation",
    [
        "Business Overview",
        "Sales Analysis",
        "Customer Analysis",
        "Seller & Product Analysis",
        "Delivery Analysis",
        "Customer Experience"
    ]
)

st.sidebar.divider()
st.sidebar.success("PostgreSQL Connected")
st.sidebar.caption("Currency: Brazilian Real (BRL)")

st.title("Cart2Insights")
st.caption("E-Commerce Business Intelligence Dashboard")

# ==================================================
# 1. BUSINESS OVERVIEW
# ==================================================

if page == "Business Overview":

    st.header("Business Overview")

    sales = query("""
        SELECT
            SUM(oi.price) AS revenue,
            SUM(oi.price + oi.freight_value)
                AS order_value,
            COUNT(DISTINCT oi.order_id)
                AS delivered_orders
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.order_status = 'delivered'
    """)

    counts = query("""
        SELECT
            (SELECT COUNT(*) FROM orders)
                AS total_orders,
            (SELECT COUNT(DISTINCT customer_unique_id)
             FROM customers) AS total_customers,
            (SELECT COUNT(*) FROM sellers)
                AS total_sellers,
            (SELECT AVG(review_score)
             FROM reviews) AS avg_review
    """)

    revenue = sales.iloc[0]["revenue"]
    order_value = sales.iloc[0]["order_value"]
    delivered = sales.iloc[0]["delivered_orders"]

    c1, c2, c3 = st.columns(3)

    c1.metric("Delivered Product Revenue", money(revenue))
    c2.metric("Total Orders",
              f"{counts.iloc[0]['total_orders']:,.0f}")
    c3.metric("Unique Customers",
              f"{counts.iloc[0]['total_customers']:,.0f}")

    c4, c5, c6 = st.columns(3)

    c4.metric("Total Sellers",
              f"{counts.iloc[0]['total_sellers']:,.0f}")
    c5.metric("Average Order Value",
              money(order_value / delivered))
    c6.metric("Average Review Score",
              f"{counts.iloc[0]['avg_review']:.2f}/5")

    monthly = query("""
        SELECT
            TO_CHAR(o.order_purchase_timestamp,
                    'YYYY-MM') AS month,
            SUM(oi.price) AS revenue
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY 1
        ORDER BY 1
    """)

    st.plotly_chart(
        px.line(monthly, x="month", y="revenue",
                markers=True,
                title="Monthly Product Revenue"),
        use_container_width=True
    )

    status = query("""
        SELECT order_status, COUNT(*) AS orders
        FROM orders
        GROUP BY order_status
    """)

    st.plotly_chart(
        px.pie(status, names="order_status",
               values="orders", hole=0.4,
               title="Order Status Distribution"),
        use_container_width=True
    )

# ==================================================
# 2. SALES ANALYSIS
# ==================================================

elif page == "Sales Analysis":

    st.header("Sales Analysis")

    monthly = query("""
        SELECT
            TO_CHAR(o.order_purchase_timestamp,
                    'YYYY-MM') AS month,
            COUNT(DISTINCT o.order_id) AS orders,
            SUM(oi.price) AS revenue,
            SUM(oi.freight_value) AS freight,
            SUM(oi.price + oi.freight_value)
                AS order_value
        FROM orders o
        JOIN order_items oi ON o.order_id = oi.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY 1
        ORDER BY 1
    """)

    years = sorted(monthly["month"].str[:4].unique())

    selected = st.multiselect(
        "Select Year",
        years,
        default=years
    )

    filtered = monthly[
        monthly["month"].str[:4].isin(selected)
    ]

    st.plotly_chart(
        px.line(filtered, x="month", y="revenue",
                markers=True,
                title="Monthly Revenue Trend"),
        use_container_width=True
    )

    show_table(filtered, "monthly_sales")

    category = query("""
        SELECT
            COALESCE(
                ct.product_category_name_english,
                p.product_category_name,
                'Unknown'
            ) AS category,
            SUM(oi.price) AS revenue,
            COUNT(*) AS items
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN products p ON oi.product_id = p.product_id
        LEFT JOIN category_translation ct
            ON p.product_category_name =
               ct.product_category_name
        WHERE o.order_status = 'delivered'
        GROUP BY 1
        ORDER BY revenue DESC
        LIMIT 15
    """)

    st.plotly_chart(
        px.bar(category, x="revenue", y="category",
               orientation="h",
               title="Top Categories by Revenue")
        .update_yaxes(autorange="reversed"),
        use_container_width=True
    )

    products = query("""
        SELECT oi.product_id,
               COUNT(*) AS items_sold,
               SUM(oi.price) AS revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY oi.product_id
        ORDER BY items_sold DESC
        LIMIT 10
    """)

    st.subheader("Top-Selling Products")
    show_table(products, "top_products")

    location = query("""
        SELECT c.customer_state AS state,
               SUM(oi.price) AS revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN customers c ON o.customer_id = c.customer_id
        WHERE o.order_status = 'delivered'
        GROUP BY 1
        ORDER BY revenue DESC
    """)

    st.plotly_chart(
        px.bar(location, x="state", y="revenue",
               title="Sales by Customer State"),
        use_container_width=True
    )

# ==================================================
# 3. CUSTOMER ANALYSIS
# ==================================================

elif page == "Customer Analysis":

    st.header("Customer Analysis")

    customers = query("""
        SELECT customer_state AS state,
               COUNT(DISTINCT customer_unique_id)
                   AS customers
        FROM customers
        GROUP BY 1
        ORDER BY customers DESC
    """)

    st.plotly_chart(
        px.bar(customers, x="state", y="customers",
               title="Customer Distribution by State"),
        use_container_width=True
    )

    spending = query("""
        WITH order_values AS (
            SELECT order_id,
                   SUM(price + freight_value)
                       AS order_value
            FROM order_items
            GROUP BY order_id
        )
        SELECT c.customer_unique_id AS customer,
               COUNT(DISTINCT o.order_id) AS orders,
               SUM(v.order_value) AS spending,
               AVG(v.order_value) AS average_order_value
        FROM customers c
        JOIN orders o ON c.customer_id = o.customer_id
        JOIN order_values v ON o.order_id = v.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY c.customer_unique_id
        ORDER BY spending DESC
    """)

    spending["customer_type"] = spending["orders"].apply(
        lambda x: "Repeat Customer"
        if x > 1 else "Single-Order Customer"
    )

    repeat = (
        spending["customer_type"]
        .value_counts()
        .rename_axis("customer_type")
        .reset_index(name="customers")
    )

    c1, c2 = st.columns(2)

    c1.metric("Purchasing Customers", f"{len(spending):,}")
    c2.metric(
        "Repeat Customer Rate",
        f"{(spending['orders'] > 1).mean() * 100:.2f}%"
    )

    st.plotly_chart(
        px.pie(repeat, names="customer_type",
               values="customers", hole=0.4,
               title="Repeat vs Single-Order Customers"),
        use_container_width=True
    )

    st.plotly_chart(
        px.histogram(spending, x="spending",
                     nbins=50,
                     title="Customer Spending Distribution"),
        use_container_width=True
    )

    st.subheader("Top 20 Customers")
    show_table(spending.head(20), "top_customers")

# ==================================================
# 4. SELLER AND PRODUCT ANALYSIS
# ==================================================

elif page == "Seller & Product Analysis":

    st.header("Seller & Product Analysis")

    sellers = query("""
        SELECT oi.seller_id,
               SUM(oi.price) AS revenue,
               COUNT(DISTINCT oi.order_id) AS orders,
               COUNT(*) AS items_sold
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        WHERE o.order_status = 'delivered'
        GROUP BY oi.seller_id
        ORDER BY revenue DESC
        LIMIT 20
    """)

    st.plotly_chart(
        px.bar(sellers.head(10),
               x="revenue", y="seller_id",
               orientation="h",
               title="Top 10 Sellers by Revenue")
        .update_yaxes(autorange="reversed"),
        use_container_width=True
    )

    show_table(sellers, "top_sellers")

    ratings = query("""
        WITH seller_orders AS (
            SELECT DISTINCT seller_id, order_id
            FROM order_items
        ),
        order_reviews AS (
            SELECT order_id,
                   AVG(review_score) AS score
            FROM reviews
            GROUP BY order_id
        )
        SELECT so.seller_id,
               COUNT(*) AS reviewed_orders,
               AVG(r.score) AS average_rating
        FROM seller_orders so
        JOIN order_reviews r
            ON so.order_id = r.order_id
        GROUP BY so.seller_id
        HAVING COUNT(*) >= 20
        ORDER BY average_rating DESC
        LIMIT 20
    """)

    st.subheader("Seller Ratings")
    st.caption("Order-level review proxy; minimum 20 reviewed orders.")
    show_table(ratings, "seller_ratings")

    category = query("""
        SELECT
            COALESCE(
                ct.product_category_name_english,
                p.product_category_name,
                'Unknown'
            ) AS category,
            COUNT(*) AS items_sold,
            SUM(oi.price) AS revenue
        FROM order_items oi
        JOIN orders o ON oi.order_id = o.order_id
        JOIN products p ON oi.product_id = p.product_id
        LEFT JOIN category_translation ct
            ON p.product_category_name =
               ct.product_category_name
        WHERE o.order_status = 'delivered'
        GROUP BY 1
        ORDER BY items_sold DESC
        LIMIT 15
    """)

    st.plotly_chart(
        px.bar(category, x="items_sold", y="category",
               orientation="h",
               title="Product Category Performance")
        .update_yaxes(autorange="reversed"),
        use_container_width=True
    )

# ==================================================
# 5. DELIVERY ANALYSIS
# ==================================================

elif page == "Delivery Analysis":

    st.header("Delivery Analysis")

    delivery = query("""
        SELECT
            o.order_id,
            c.customer_state AS state,
            o.order_delivered_customer_date::DATE -
            o.order_purchase_timestamp::DATE
                AS delivery_days,
            o.order_delivered_customer_date::DATE -
            o.order_estimated_delivery_date::DATE
                AS delay_days,
            CASE
                WHEN o.order_delivered_customer_date::DATE
                     <= o.order_estimated_delivery_date::DATE
                THEN 'On Time'
                ELSE 'Delayed'
            END AS delivery_status
        FROM orders o
        JOIN customers c ON o.customer_id = c.customer_id
        WHERE o.order_status = 'delivered'
          AND o.order_delivered_customer_date IS NOT NULL
          AND o.order_estimated_delivery_date IS NOT NULL
          AND o.order_purchase_timestamp IS NOT NULL
          AND o.order_delivered_customer_date
              >= o.order_purchase_timestamp
    """)

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average Delivery Days",
        f"{delivery['delivery_days'].mean():.2f}"
    )

    c2.metric(
        "On-Time Rate",
        f"{(delivery['delivery_status'] == 'On Time').mean() * 100:.2f}%"
    )

    c3.metric(
        "Delayed Orders",
        f"{(delivery['delivery_status'] == 'Delayed').sum():,}"
    )

    status = (
        delivery["delivery_status"]
        .value_counts()
        .rename_axis("status")
        .reset_index(name="orders")
    )

    st.plotly_chart(
        px.pie(status, names="status", values="orders",
               hole=0.4,
               title="On-Time vs Delayed Orders"),
        use_container_width=True
    )

    state = (
        delivery.groupby("state")["delivery_days"]
        .mean()
        .reset_index()
        .sort_values("delivery_days", ascending=False)
    )

    st.plotly_chart(
        px.bar(state, x="state", y="delivery_days",
               title="Average Delivery Days by State"),
        use_container_width=True
    )

    review = query("""
        SELECT order_id,
               AVG(review_score) AS review_score
        FROM reviews
        GROUP BY order_id
    """)

    merged = delivery.merge(review, on="order_id")

    st.plotly_chart(
        px.box(merged, x="delivery_status",
               y="review_score",
               title="Delivery Performance vs Review Score"),
        use_container_width=True
    )

    st.plotly_chart(
        px.scatter(
            merged.sample(min(5000, len(merged)),
                          random_state=42),
            x="delay_days",
            y="review_score",
            color="delivery_status",
            title="Delivery Delay vs Customer Rating"
        ),
        use_container_width=True
    )

# ==================================================
# 6. CUSTOMER EXPERIENCE
# ==================================================

elif page == "Customer Experience":

    st.header("Customer Experience")

    reviews = query("""
        SELECT review_score,
               COUNT(*) AS reviews
        FROM reviews
        GROUP BY review_score
        ORDER BY review_score
    """)

    st.plotly_chart(
        px.bar(reviews, x="review_score", y="reviews",
               title="Review Score Distribution"),
        use_container_width=True
    )

    category_reviews = query("""
        WITH order_categories AS (
            SELECT DISTINCT
                oi.order_id,
                p.product_category_name
            FROM order_items oi
            JOIN products p
                ON oi.product_id = p.product_id
        ),
        order_reviews AS (
            SELECT order_id,
                   AVG(review_score) AS score
            FROM reviews
            GROUP BY order_id
        )
        SELECT
            COALESCE(
                ct.product_category_name_english,
                oc.product_category_name,
                'Unknown'
            ) AS category,
            AVG(r.score) AS average_rating,
            COUNT(*) AS reviewed_orders
        FROM order_categories oc
        JOIN order_reviews r ON oc.order_id = r.order_id
        LEFT JOIN category_translation ct
            ON oc.product_category_name =
               ct.product_category_name
        GROUP BY 1
        HAVING COUNT(*) >= 20
        ORDER BY average_rating DESC
    """)

    st.plotly_chart(
        px.bar(category_reviews.head(15),
               x="average_rating", y="category",
               orientation="h",
               title="Highest-Rated Product Categories")
        .update_yaxes(autorange="reversed"),
        use_container_width=True
    )

    show_table(category_reviews, "category_reviews")

    rating_delivery = query("""
        WITH order_reviews AS (
            SELECT order_id,
                   AVG(review_score) AS score
            FROM reviews
            GROUP BY order_id
        )
        SELECT
            CASE
                WHEN o.order_delivered_customer_date::DATE
                     <= o.order_estimated_delivery_date::DATE
                THEN 'On Time'
                ELSE 'Delayed'
            END AS delivery_status,
            AVG(r.score) AS average_rating,
            COUNT(*) AS reviewed_orders
        FROM orders o
        JOIN order_reviews r ON o.order_id = r.order_id
        WHERE o.order_status = 'delivered'
          AND o.order_delivered_customer_date IS NOT NULL
          AND o.order_estimated_delivery_date IS NOT NULL
          AND o.order_delivered_customer_date
              >= o.order_purchase_timestamp
        GROUP BY 1
    """)

    st.plotly_chart(
        px.bar(rating_delivery,
               x="delivery_status",
               y="average_rating",
               color="delivery_status",
               title="Customer Rating vs Delivery Performance"),
        use_container_width=True
    )

    st.subheader("Business Recommendations")

    st.markdown("""
    - Improve delivery performance in slower regions.
    - Investigate products with consistently low ratings.
    - Monitor seller performance and order fulfillment.
    - Encourage repeat purchases through retention programs.
    - Investigate the higher non-delivery rate among voucher orders.
    """)

# FOOTER
st.divider()
st.caption(
    "Cart2Insights | Python | PostgreSQL | "
    "Pandas | Streamlit | Plotly"
)
