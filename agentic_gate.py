# Import DuckDB for local analytical database queries.
import duckdb
# Import requests to handle HTTP communication with the local Ollama API.
import requests

# Connect to DuckDB database in read-only mode to prevent file lock conflicts.
conn = duckdb.connect("trust_and_safety_pipeline.duckdb", read_only=True)

# Query schema metadata EXCLUSIVELY for the staging table.
# This prevents the LLM from evaluating production data.
schema_profile = conn.execute("DESCRIBE staging_moderation.moderation_events").fetchall()

# Format extracted schema output into a standardized string representation.
formatted_schema = "\n".join([f"- Column: {row[0]}, Type: {row[1]}" for row in schema_profile])

# Define the baseline schema for deterministic comparison.
expected_baseline = """
- Column: event_id, Type: VARCHAR
- Column: timestamp, Type: TIMESTAMP WITH TIME ZONE
- Column: action_taken, Type: VARCHAR
- Column: violation__type, Type: VARCHAR
- Column: violation__risk_score, Type: DOUBLE
- Column: user__user_id, Type: VARCHAR
- Column: user__account_age_days, Type: BIGINT
- Column: _dlt_load_id, Type: VARCHAR
- Column: _dlt_id, Type: VARCHAR
"""

# Define highly restrictive system prompt enforcing strict comparison logic.
system_prompt = f"""
You are the Quarantine Gate for a data engineering pipeline. 
Your ONLY job is to compare the CURRENT SCHEMA against the EXPECTED BASELINE.

EXPECTED BASELINE:
{expected_baseline}

RULES:
1. If the CURRENT SCHEMA contains ANY columns not present in the EXPECTED BASELINE, output exactly: 'QUARANTINED: Drift detected - Unexpected columns found.'
2. If dlt variant columns (ending in __v_text, __v_double, etc.) are present, output exactly: 'QUARANTINED: Drift detected - Type collision variant found.'
3. If the schemas match exactly, output exactly: 'APPROVED: Schema matches expected profile.'

Do not provide conversational filler. Output only the status string.
"""

# Construct payload for Ollama chat endpoint.
payload = {
    "model": "llama3:latest",
    "messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"CURRENT SCHEMA:\n{formatted_schema}"}
    ],
    "stream": False
}

# Send HTTP POST request to local Ollama API instance.
response = requests.post("http://localhost:11434/api/chat", json=payload)
response.raise_for_status()

# Output extracted database schema profile to stdout.
print(f"--- DETERMINISTIC SCHEMA ---\n{formatted_schema}\n")

# Output model evaluation content extracted from API response object.
print(f"--- AGENTIC EVALUATION ---\n{response.json().get('message', {}).get('content')}")