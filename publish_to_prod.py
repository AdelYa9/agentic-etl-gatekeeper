# Import DuckDB for local analytical database queries.
import duckdb

# Connect to DuckDB database in read/write mode.
conn = duckdb.connect("trust_and_safety_pipeline.duckdb")

# Create the production schema if it doesn't exist.
conn.execute("CREATE SCHEMA IF NOT EXISTS prod_moderation")

# Create the production table mirroring the staging structure if it does not exist.
conn.execute("""
    CREATE TABLE IF NOT EXISTS prod_moderation.moderation_events AS 
    SELECT * FROM staging_moderation.moderation_events LIMIT 0
""")

# Append the approved data from staging into the production table.
conn.execute("""
    INSERT INTO prod_moderation.moderation_events 
    SELECT * FROM staging_moderation.moderation_events
""")

# Output success metric to stdout.
print("SUCCESS: Staging data securely published to production.")