import duckdb
from app.database.connection import DB_PATH

con = duckdb.connect(DB_PATH, read_only=True)
print(con.execute("DESCRIBE accounts").fetchdf())
con.close()
