import sqlite3

conn = sqlite3.connect("g116_servicemate.db")
cursor = conn.cursor()

# Customers
cursor.execute("""
CREATE TABLE IF NOT EXISTS g116_spra_customers (
    customer_id TEXT PRIMARY KEY,
    name TEXT,
    phone TEXT
)
""")

# Appliances
cursor.execute("""
CREATE TABLE IF NOT EXISTS g116_spra_appliances (
    appliance_id TEXT PRIMARY KEY,
    customer_id TEXT,
    type TEXT,
    brand TEXT,
    warranty_expiry TEXT
)
""")

# Visits
cursor.execute("""
CREATE TABLE IF NOT EXISTS g116_spra_visits (
    visit_id TEXT PRIMARY KEY,
    customer_id TEXT,
    appliance_id TEXT,
    visit_date TEXT,
    status TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS g116_spra_memory (
    customer_id TEXT,
    memory_key TEXT,
    memory_value TEXT,
    updated_at TEXT,
     PRIMARY KEY (customer_id, memory_key)
)
""")


# Sample data
cursor.executemany(
    "INSERT OR REPLACE INTO g116_spra_customers VALUES (?,?,?)",
    [
        ("C001", "Alice Johnson", "555-1001"),
        ("C002", "Bob Smith", "555-1002")
    ]
)

cursor.executemany(
    "INSERT OR REPLACE INTO g116_spra_appliances VALUES (?,?,?,?,?)",
    [
        ("A101", "C001", "Washing Machine", "Samsung", "2027-06-30"),
        ("A102", "C001", "Refrigerator", "LG", "2024-05-10")
    ]
)

conn.commit()
conn.close()

print("Database created successfully!")
