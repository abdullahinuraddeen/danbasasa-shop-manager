
import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

st.set_page_config(
    page_title="Danbasasa Shop Manager",
    page_icon="🏪",
    layout="wide"
)

DB = "danbasasa.db"

def connect():
    return sqlite3.connect(DB)

def setup():
    with connect() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                selling_price REAL
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS purchases (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                quantity REAL,
                cost_price REAL,
                transaction_date TEXT
            )
        """)
        con.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                quantity REAL,
                selling_price REAL,
                cost_price REAL,
                transaction_date TEXT
            )
        """)

        count = con.execute(
            "SELECT COUNT(*) FROM products"
        ).fetchone()[0]

        if count == 0:
            products = [
                ("Beans chaff", 15500),
                ("Wheat flour", 19000),
                ("Groundnut shell", 3000),
                ("Bitter leaf", 3500)
            ]
            con.executemany(
                "INSERT INTO products (name, selling_price) VALUES (?, ?)",
                products
            )

def get_products():
    with connect() as con:
        return pd.read_sql_query(
            "SELECT * FROM products ORDER BY name", con
        )

def get_stock(product_id):
    with connect() as con:
        bought = con.execute(
            "SELECT COALESCE(SUM(quantity),0) FROM purchases WHERE product_id=?",
            (product_id,)
        ).fetchone()[0]

        sold = con.execute(
            "SELECT COALESCE(SUM(quantity),0) FROM sales WHERE product_id=?",
            (product_id,)
        ).fetchone()[0]

    return bought - sold

setup()

st.title("🏪 DANBASASA GLOBAL ENTERPRISE")
st.subheader("Shop Management System")
st.caption("Inventory | Purchases | Sales | Daily Reports")

products = get_products()

menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Products",
        "Buy Stock",
        "Sell Stock",
        "Stock Balance",
        "Daily Reports"
    ]
)

if menu == "Dashboard":
    with connect() as con:
        today_sales = con.execute(
            "SELECT COALESCE(SUM(quantity*selling_price),0) FROM sales WHERE transaction_date=?",
            (str(date.today()),)
        ).fetchone()[0]

        today_purchases = con.execute(
            "SELECT COALESCE(SUM(quantity*cost_price),0) FROM purchases WHERE transaction_date=?",
            (str(date.today()),)
        ).fetchone()[0]

        today_profit = con.execute(
            "SELECT COALESCE(SUM(quantity*(selling_price-cost_price)),0) FROM sales WHERE transaction_date=?",
            (str(date.today()),)
        ).fetchone()[0]

    a, b, c = st.columns(3)
    a.metric("Today's Sales", f"₦{today_sales:,.2f}")
    b.metric("Today's Purchases", f"₦{today_purchases:,.2f}")
    c.metric("Today's Gross Profit", f"₦{today_profit:,.2f}")

    st.info("Use the menu to record your daily shop activities.")

elif menu == "Products":
    st.header("Product Management")

    with st.form("add_product"):
        name = st.text_input("Product name")
        price = st.number_input(
            "Selling price per bag (₦)",
            min_value=0.0,
            step=500.0
        )
        add = st.form_submit_button("Add Product")

        if add:
            if name.strip() and price > 0:
                try:
                    with connect() as con:
                        con.execute(
                            "INSERT INTO products (name, selling_price) VALUES (?,?)",
                            (name.strip(), price)
                        )
                    st.success("Product added successfully.")
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("This product already exists.")
            else:
                st.error("Enter a product name and valid price.")

    st.subheader("Registered Products")
    st.dataframe(products, use_container_width=True)
elif menu == "Buy Stock":
        st.header("Record Goods Purchased")

        if not products.empty:
            selected = st.selectbox("Select product", products["name"])
            product = products[products["name"] == selected].iloc[0]

            with st.form("purchase"):
                quantity = st.number_input(
                    "Number of bags purchased",
                    min_value=0.0,
                    step=1.0
                )

                cost = st.number_input(
                    "Buying cost per bag (₦)",
                    min_value=0.0,
                    value=13000.0,
                    step=500.0
                )

                purchase_date = st.date_input(
                    "Purchase date",
                    value=date.today()
                )

                submit = st.form_submit_button("Save Purchase")

                if submit:
                    if quantity > 0 and cost > 0:
                        with connect() as con:
                            con.execute("""
                                INSERT INTO purchases
                                (product_id, quantity, cost_price, transaction_date)
                                VALUES (?, ?, ?, ?)
                            """, (
                                int(product["id"]),
                                quantity,
                                cost,
                                str(purchase_date)
                            ))

                        st.success("Purchase recorded successfully.")
                    else:
                        st.error("Enter a valid quantity and buying cost.")
        else:
            st.warning("Please add a product first.")
                        
"Purchase Corrections",
st.header("Record Goods Purchased")
if not products.empty:
        selected = st.selectbox("Select product", products["name"])
        product = products[products["name"] == selected].iloc[0]
        with st.form("purchase"):
            quantity = st.number_input(
                "Number of bags purchased",
                min_value=0.0,
                step=1.0
            )
            cost = st.number_input(
                "Buying cost per bag (₦)",
                min_value=0.0,
                step=500.0
            )
            purchase_date = st.date_input("Purchase date", value=date.today())
            submit = st.form_submit_button("Save Purchase")

            if submit:
                if quantity > 0 and cost > 0:
                    with connect() as con:
                        con.execute("""
                            INSERT INTO purchases
                            (product_id, quantity, cost_price, transaction_date)
                            VALUES (?, ?, ?, ?)
                        """, (
                            int(product["id"]),
                            quantity,
                            cost,
                            str(purchase_date)
                        ))
                    st.success("Purchase recorded successfully.")
                else:
                    st.error("Enter a quantity and buying cost above zero.")
elif menu == "Sell Stock":
    st.header("Record goods sold")
    st.success("sale recorded...")
    st.header("Correct Purchase Records")

    with connect() as con:
        records = pd.read_sql_query("""
            SELECT b.id, p.name AS Product,
                   b.quantity AS Bags,
                   b.cost_price AS Buying_Price,
                   b.transaction_date AS Date
            FROM purchases b
            JOIN products p ON p.id=b.product_id
            ORDER BY b.id DESC
        """, con)

    st.dataframe(records, use_container_width=True)

    if not records.empty:
        selected_id = st.selectbox(
            "Select incorrect purchase ID",
            records["id"].tolist()
        )

        confirm = st.checkbox(
            "I confirm this is the incorrect purchase."
        )

        if st.button("Delete Incorrect Purchase"):
            if confirm:
                with connect() as con:
                    con.execute(
                        "DELETE FROM purchases WHERE id=?",
                        (selected_id,)
                    )
                st.success("Incorrect purchase deleted.")
                st.rerun()
            else:
                st.warning("Please confirm before deleting.")
    else:
        st.info("No purchase records found.")

    st.header("Record Goods Sold")

    if not products.empty:
        selected = st.selectbox("Select product", products["name"])
        product = products[products["name"] == selected].iloc[0]
        available = get_stock(int(product["id"]))

        st.metric("Available bags", f"{available:,.2f}")

        with st.form("sale"):
            quantity = st.number_input(
                "Number of bags sold",
                min_value=0.0,
                step=1.0
            )
            price = st.number_input(
                "Selling price per bag (₦)",
                min_value=0.0,
                value=float(product["selling_price"]),
                step=500.0
            )
            sale_date = st.date_input("Sale date", value=date.today())
            submit = st.form_submit_button("Save Sale")

            if submit:
                if quantity <= 0 or price <= 0:
                    st.error("Enter a valid quantity and price.")
                elif quantity > available:
                    st.error("Not enough stock available.")
                else:
                    with connect() as con:
                        total_bought, total_cost = con.execute("""
                            SELECT COALESCE(SUM(quantity),0),
                                   COALESCE(SUM(quantity*cost_price),0)
                            FROM purchases WHERE product_id=?
                        """, (int(product["id"]),)).fetchone()

                        total_sold, previous_cost = con.execute("""
                            SELECT COALESCE(SUM(quantity),0),
                                   COALESCE(SUM(quantity*cost_price),0)
                            FROM sales WHERE product_id=?
                        """, (int(product["id"]),)).fetchone()

                        remaining = total_bought - total_sold
                        remaining_cost = total_cost - previous_cost
                        average_cost = (
                            remaining_cost / remaining
                            if remaining > 0 else 0
                        )

                        con.execute("""
                            INSERT INTO sales
                            (product_id, quantity, selling_price,
                             cost_price, transaction_date)
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            int(product["id"]),
                            quantity,
                            price,
                            average_cost,
                            str(sale_date)
                        ))

                    st.success("Sale recorded and stock updated.")

elif menu == "Stock Balance":
    st.header("Current Stock Balance")

    rows = []
    for _, product in products.iterrows():
        stock = get_stock(int(product["id"]))
        rows.append({
            "Product": product["name"],
            "Available Bags": stock,
            "Selling Price": product["selling_price"],
            "Stock Sales Value": stock * product["selling_price"]
        })

    st.dataframe(pd.DataFrame(rows), use_container_width=True)

elif menu == "Daily Reports":
    st.header("Daily Business Reports")
    report_date = st.date_input("Choose report date", value=date.today())
    day = str(report_date)

    with connect() as con:
        sales = pd.read_sql_query("""
            SELECT p.name AS Product,
                   s.quantity AS Bags,
                   s.selling_price AS Selling_Price,
                   s.quantity*s.selling_price AS Sales_Amount,
                   s.quantity*(s.selling_price-s.cost_price) AS Gross_Profit
            FROM sales s JOIN products p ON p.id=s.product_id
            WHERE s.transaction_date=?
        """, con, params=(day,))

        purchases = pd.read_sql_query("""
            SELECT p.name AS Product,
                   b.quantity AS Bags,
                   b.cost_price AS Buying_Price,
                   b.quantity*b.cost_price AS Purchase_Amount
            FROM purchases b JOIN products p ON p.id=b.product_id
            WHERE b.transaction_date=?
        """, con, params=(day,))

    st.subheader("Sales")
    st.dataframe(sales, use_container_width=True)

    st.subheader("Purchases")
    st.dataframe(purchases, use_container_width=True)

    total_sales = sales["Sales_Amount"].sum() if not sales.empty else 0
    total_buy = purchases["Purchase_Amount"].sum() if not purchases.empty else 0
    profit = sales["Gross_Profit"].sum() if not sales.empty else 0

    x, y, z = st.columns(3)
    x.metric("Sales", f"₦{total_sales:,.2f}")
    y.metric("Purchases", f"₦{total_buy:,.2f}")
    z.metric("Gross Profit", f"₦{profit:,.2f}")

st.divider()
st.caption("Danbasasa Global Enterprise | Shop Management System")
