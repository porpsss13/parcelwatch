import duckdb

def create_validation_views(con):
# Create reusable views
    con.execute("""
    CREATE TEMP VIEW raw_orders AS
    SELECT * FROM read_csv_auto(
        'data/raw/olist_orders_dataset.csv',
        all_varchar=true
    )
    """)

    con.execute("""
        CREATE TEMP VIEW unique_orders AS
        SELECT DISTINCT * FROM raw_orders
    """)

    con.execute("""
        CREATE TEMP VIEW conflicting_orders AS
        SELECT order_id, COUNT(*) AS record_count
        FROM unique_orders
        GROUP BY order_id
        HAVING COUNT(*) > 1
    """)

    con.execute("""
        CREATE TEMP VIEW parsed_orders AS
        SELECT *,
            TRY_CAST(order_delivered_carrier_date AS TIMESTAMP) AS carrier_ts,
            TRY_CAST(order_delivered_customer_date AS TIMESTAMP) AS delivery_ts,
            TRY_CAST(order_estimated_delivery_date AS TIMESTAMP) AS estimated_ts
        FROM unique_orders
    """)

    con.execute("""
        CREATE TEMP VIEW classified_orders AS
        SELECT *,
            CASE
                WHEN order_id IS NULL OR TRIM(order_id) = '' THEN 'Rejected: Missing Order ID'
                WHEN order_id IN (SELECT order_id FROM conflicting_orders) THEN 'Rejected: Conflicting Order ID'
                WHEN order_delivered_carrier_date IS NOT NULL AND TRIM(order_delivered_carrier_date) != '' AND carrier_ts IS NULL THEN 'Rejected: Malformed Carrier Date'
                WHEN order_delivered_customer_date IS NOT NULL AND TRIM(order_delivered_customer_date) != '' AND delivery_ts IS NULL THEN 'Rejected: Malformed Customer Delivery Date'
                WHEN order_estimated_delivery_date IS NOT NULL AND TRIM(order_estimated_delivery_date) != '' AND estimated_ts IS NULL THEN 'Rejected: Malformed Estimated Delivery Date'
                WHEN estimated_ts IS NULL THEN 'Rejected: Missing Estimated Delivery Date'
                WHEN delivery_ts < carrier_ts THEN 'Rejected: Invalid Delivery Sequence'
                WHEN carrier_ts IS NULL THEN 'Out of scope: Missing carrier handoff'
                WHEN carrier_ts < '2018-02-01' OR carrier_ts >= '2018-03-01' THEN 'Out of scope: Outside February'
                ELSE 'Accepted'
            END AS validation_result
        FROM parsed_orders
    """)
    
if __name__ == "__main__":
    con = duckdb.connect()
    create_validation_views(con)

    # Count original records
    con.execute("SELECT COUNT(*) FROM raw_orders")
    total_records = con.fetchone()[0]
    print("Total records:", total_records)

    # Count unique records
    con.execute("SELECT COUNT(*) FROM unique_orders")
    unique_records = con.fetchone()[0]
    print("Unique records:", unique_records)

    # Count exact duplicates
    print("Exact duplicates:", total_records - unique_records)

    # Check conflicting orders
    con.execute("SELECT COUNT(*) FROM conflicting_orders")
    print("Conflicting order IDs:", con.fetchone())

    # Count February handoffs
    con.execute("""
        SELECT COUNT(*) FROM unique_orders
        WHERE TRY_CAST(order_delivered_carrier_date AS TIMESTAMP) >= '2018-02-01'
        AND TRY_CAST(order_delivered_carrier_date AS TIMESTAMP) < '2018-03-01'
    """)
    print("February handoffs:", con.fetchone())

    # Check invalid delivery sequences
    con.execute("""
        SELECT COUNT(*) FROM unique_orders
        WHERE TRY_CAST(order_delivered_customer_date AS TIMESTAMP)
            < TRY_CAST(order_delivered_carrier_date AS TIMESTAMP)
    """)
    print("Invalid delivery sequences:", con.fetchone())

    # Check invalid February delivery sequences
    con.execute("""
        SELECT COUNT(*) FROM unique_orders
        WHERE TRY_CAST(order_delivered_customer_date AS TIMESTAMP)
            < TRY_CAST(order_delivered_carrier_date AS TIMESTAMP)
        AND TRY_CAST(order_delivered_carrier_date AS TIMESTAMP) >= '2018-02-01'
        AND TRY_CAST(order_delivered_carrier_date AS TIMESTAMP) < '2018-03-01'
    """)
    print("Invalid February delivery sequences:", con.fetchone())

    # Check missing or blank order IDs
    con.execute("""
        SELECT COUNT(*) FROM unique_orders
        WHERE order_id IS NULL OR TRIM(order_id) = ''
    """)
    print("Invalid order IDs:", con.fetchone())

    # Check malformed carrier dates
    con.execute("""
        SELECT COUNT(*) FROM unique_orders
        WHERE order_delivered_carrier_date IS NOT NULL
        AND TRIM(order_delivered_carrier_date) != ''
        AND TRY_CAST(order_delivered_carrier_date AS TIMESTAMP) IS NULL
    """)
    print("Malformed carrier dates:", con.fetchone())

    # Check malformed customer delivery dates
    con.execute("""
        SELECT COUNT(*) FROM unique_orders
        WHERE order_delivered_customer_date IS NOT NULL
        AND TRIM(order_delivered_customer_date) != ''
        AND TRY_CAST(order_delivered_customer_date AS TIMESTAMP) IS NULL
    """)
    print("Malformed customer delivery dates:", con.fetchone())

    # Check malformed estimated delivery dates
    con.execute("""
        SELECT COUNT(*) FROM unique_orders
        WHERE order_estimated_delivery_date IS NOT NULL
        AND TRIM(order_estimated_delivery_date) != ''
        AND TRY_CAST(order_estimated_delivery_date AS TIMESTAMP) IS NULL
    """)
    print("Malformed estimated delivery dates:", con.fetchone())

    con.execute("""
        SELECT validation_result, COUNT(*) AS count
        FROM classified_orders
        GROUP BY validation_result
    """)
    print("Validation results:", con.fetchall())

    con.execute("""
        SELECT order_id, carrier_ts, delivery_ts, estimated_ts, validation_result
        FROM classified_orders
        WHERE validation_result = 'Rejected: Invalid Delivery Sequence'
        limit 1
    """)
    print("Rejected orders:", con.fetchall())