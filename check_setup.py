import duckdb

con = duckdb.connect()
con.execute("SELECT 5 + 5")
print(con.fetchone())