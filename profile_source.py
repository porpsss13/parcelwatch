import duckdb

con = duckdb.connect()

# Preview dataset
con.execute("SELECT * FROM read_csv_auto('data/raw/olist_orders_dataset.csv') LIMIT 5")
print("Preview:", con.fetchall())

# Total records
con.execute("SELECT COUNT(*) FROM read_csv_auto('data/raw/olist_orders_dataset.csv')")
print("Total records:", con.fetchone())

# Unique order IDs
con.execute("SELECT COUNT(DISTINCT order_id) FROM read_csv_auto('data/raw/olist_orders_dataset.csv')")
print("Unique order IDs:", con.fetchone())

# Missing carrier dates
con.execute("SELECT COUNT(*) FROM read_csv_auto('data/raw/olist_orders_dataset.csv') WHERE order_delivered_carrier_date IS NULL")
print("Missing carrier dates:", con.fetchone())

# Missing customer delivery dates
con.execute("SELECT COUNT(*) FROM read_csv_auto('data/raw/olist_orders_dataset.csv') WHERE order_delivered_customer_date IS NULL")
print("Missing customer delivery dates:", con.fetchone())

# Missing estimated delivery dates
con.execute("SELECT COUNT(*) FROM read_csv_auto('data/raw/olist_orders_dataset.csv') WHERE order_estimated_delivery_date IS NULL")
print("Missing estimated delivery dates:", con.fetchone())

con.execute("SELECT * FROM read_csv_auto('data/raw/olist_orders_dataset.csv') WHERE order_id = 'fbf9ac61453ac646ce8ad9783d7d0af6'")
print("Order details:", con.fetchone())