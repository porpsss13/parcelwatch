import csv
import pathlib

import duckdb
from validate_orders import create_validation_views

from datetime import date, timedelta

handoff_a = {'order_id': 'order_a', 'event_date': '2018-02-26', 'event_type': 'handoff', 'estimated_delivery_date': '2018-03-12', 'receipt_date': '2018-02-26'}
delivery_a = {'order_id': 'order_a', 'event_date': '2018-03-12', 'event_type': 'delivery', 'estimated_delivery_date': None, 'receipt_date': '2018-03-14'}
handoff_b = {'order_id': 'order_b', 'event_date': '2018-02-26', 'event_type': 'handoff', 'estimated_delivery_date': '2018-03-12', 'receipt_date': '2018-02-26'}
handoff_c = {'order_id': 'order_c', 'event_date': '2018-02-27', 'event_type': 'handoff', 'estimated_delivery_date': '2018-03-13', 'receipt_date': '2018-02-27'}
delivery_c = {'order_id': 'order_c', 'event_date': '2018-03-13', 'event_type': 'delivery', 'estimated_delivery_date': None, 'receipt_date': '2018-03-13'}

events = [handoff_a, delivery_a, handoff_b, handoff_c, delivery_c]

replay_dates = []
current_date = date(2018, 2, 1)
end_date = date(2018, 3, 31)
while current_date <= end_date:
    replay_dates.append(current_date.isoformat())
    current_date += timedelta(days=1)

def write_daily_files(events, output_dir):
    # Group events by receipt date
    pathlib.Path(f'{output_dir}').mkdir(parents=True, exist_ok=True)
    manifest = []
    grouped_events = {}
    for event in events:
        receipt_date = event['receipt_date']
        if receipt_date not in grouped_events:
            grouped_events[receipt_date] = []
        grouped_events[receipt_date].append(event)
    for receipt_date in replay_dates:
        daily_events = grouped_events.get(receipt_date, [])
        print(f"Events for receipt date {receipt_date}: {len(daily_events)} events")
        manifest.append({'receipt_date': receipt_date, 'filename': f'{receipt_date}.csv', 'expected_event_count': len(daily_events)})
        sorted_events = sorted(daily_events, key=lambda x: (x['order_id'], x['event_date']))
        # Save events to CSV file
        with open(f'{output_dir}/{receipt_date}.csv', 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['order_id', 'event_date', 'event_type', 'estimated_delivery_date', 'receipt_date'])
            writer.writeheader()
            for event in sorted_events:
                writer.writerow(event)
    print(f"Manifest: {manifest}, {len(manifest)} days")
    with open (f'{output_dir}_manifest.csv', 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['receipt_date', 'filename', 'expected_event_count'])
        writer.writeheader()
        for entry in manifest:
            writer.writerow(entry)

write_daily_files(events, output_dir='data/replay/fictional')

con = duckdb.connect()
create_validation_views(con)
con.execute("SELECT COUNT(*) FROM classified_orders WHERE validation_result = 'Accepted'")
print("Total classified orders:", con.fetchone())

con.execute("""SELECT order_id, strftime('%Y-%m-%d', carrier_ts) AS event_date,
            'handoff' AS event_type, strftime('%Y-%m-%d', estimated_ts) AS estimated_delivery_date,
            strftime('%Y-%m-%d', carrier_ts) AS receipt_date
            FROM classified_orders
            WHERE validation_result = 'Accepted'""")
olist_events = []
for row in con.fetchall():
    olist_events.append(dict(zip(['order_id', 'event_date', 'event_type', 'estimated_delivery_date', 'receipt_date'], row)))
print(len(olist_events), "events generated for replay")
print("Sample event:")
print(olist_events[0])

con.execute("""SELECT order_id, strftime('%Y-%m-%d', delivery_ts) AS event_date,
            'delivery' AS event_type, NULL AS estimated_delivery_date,
            strftime('%Y-%m-%d', delivery_ts) AS receipt_date
            FROM classified_orders
            WHERE validation_result = 'Accepted'
            AND delivery_ts IS NOT NULL
            AND delivery_ts < '2018-04-01'""")
for row in con.fetchall():
    olist_events.append(dict(zip(['order_id', 'event_date', 'event_type', 'estimated_delivery_date', 'receipt_date'], row)))
print(len(olist_events), "events generated for replay")

write_daily_files(olist_events, output_dir='data/replay/olist')

con.execute("SELECT COUNT(*) FROM read_csv_auto('data/replay/olist/2018-*.csv', header=True)")
print("Total replay events:", con.fetchone()[0])

def validate_replay_files(con, output_dir):
    print(f"\nValidating: {output_dir}")
    con.execute(f"SELECT COUNT(*), SUM(expected_event_count) FROM read_csv_auto('{output_dir}_manifest.csv', header=True)")
    total_days, expected_events = con.fetchone()
    print(f"Total days in manifest: {total_days}, expected events: {expected_events}")
    con.execute(f"SELECT COUNT(*) FROM read_csv_auto('{output_dir}/2018-*.csv', header=True)")
    actual_events = con.fetchone()[0]
    print(f"Actual events in replay files: {actual_events}")

    if expected_events == actual_events:
        print("Event counts match between manifest and actual replay files.")
    else:
        print(f"Event count mismatch. Expected: {expected_events}, Actual: {actual_events}")

    received_files = []
    actual_counts = {}

    for file in pathlib.Path(output_dir).glob('2018-*.csv'):
        received_files.append(file.name)
        
        with file.open(newline='') as f:
            reader = csv.DictReader(f)
            row_count = sum(1 for row in reader)
            actual_counts[file.name] = row_count

    print(len(received_files))

    con.execute(f"SELECT filename, expected_event_count FROM read_csv_auto('{output_dir}_manifest.csv', header=True)")
    manifest = con.fetchall()

    missing = []
    mismatched = []
    for filename, expected_count in manifest:
        if filename not in received_files:
            missing.append(filename)
        elif actual_counts.get(filename) != expected_count:
            mismatched.append(filename)
    print(f"Missing files: {missing}")
    print(f"Mismatched files: {mismatched}")
    
validate_replay_files(con, 'data/replay/fictional')
validate_replay_files(con, 'data/replay/olist')