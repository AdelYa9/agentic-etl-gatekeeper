# Import dlt for dynamic schema inference and data loading.
import dlt
# Import json to read the local mock data file into memory.
import json

# Open the newly healed data file in read-only mode.
with open("healed_logs.json", "r") as file:
    healed_data = json.load(file)

# Initialize the pipeline targeting the isolated staging schema.
pipeline = dlt.pipeline(
    pipeline_name="trust_and_safety_pipeline",
    destination="duckdb",
    dataset_name="staging_moderation"
)

# Wipe the corrupted staging schema and dlt's internal memory.
pipeline.drop()

# Execute the load process with the sanitized payload into a fresh staging table.
load_info = pipeline.run(
    healed_data,
    table_name="moderation_events",
    write_disposition="replace"
)

# Output pipeline execution summary to stdout.
print(load_info)