import duckdb
from app.database.connection import DB_PATH

CSV_PATH = "data/accounts.csv"

con = duckdb.connect(DB_PATH)

# Drop the old table
con.execute("DROP TABLE IF EXISTS accounts")

# Recreate table from CSV (auto-detects schema)
con.execute(f"""
CREATE TABLE accounts AS
SELECT *
FROM read_csv_auto('{CSV_PATH}')
""")

# Verify new schema
print(con.execute("DESCRIBE accounts").fetchdf())

con.close()

print("✅ accounts table rebuilt successfully with latitude and longitude.")