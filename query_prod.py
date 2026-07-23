# Import the DuckDB library to interact with our local analytical database.
import duckdb

# Connect to the database in read-only mode to prevent accidental file locks or modifications.
conn = duckdb.connect("trust_and_safety_pipeline.duckdb", read_only=True)

# Execute a SQL query targeting all columns and rows in the production table.
result = conn.execute("SELECT * FROM prod_moderation.moderation_events")

# Dynamically extract the column names from the query's metadata description.
columns = [col[0] for col in result.description]

# Fetch all the actual data rows returned by the executed query.
rows = result.fetchall()

# Print a header row to the terminal, joining the column names with a pipe separator.
print(" | ".join(columns))

# Print a visual divider line to separate the headers from the data.
print("-" * 120)

# Iterate through every row retrieved from the database.
for row in rows:
    # Convert every value in the row to a string, join them with pipes, and print to the terminal.
    print(" | ".join(str(val) for val in row))

# Close the database connection to securely release the file lock.
conn.close()