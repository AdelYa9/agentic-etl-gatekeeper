# Import dlt for dynamic schema inference and data loading.
import dlt
# Import json to read the local mock data file into memory.
import json

# Open the corrupted/drifted data file in read-only mode.
with open("drifted_logs.json", "r") as file:
    drifted_data = json.load(file)

# Initialize the pipeline targeting the isolated staging schema.
# The schema drift will occur safely in staging, leaving production untouched.
pipeline = dlt.pipeline(
    pipeline_name="trust_and_safety_pipeline",
    destination="duckdb",
    dataset_name="staging_moderation"
)

# Execute the load process, overwriting the staging table with corrupted data.
load_info = pipeline.run(
    drifted_data,
    table_name="moderation_events",
    write_disposition="replace"
)

# Output pipeline execution summary to stdout to verify completion.
print(load_info)