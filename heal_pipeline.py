import json
import requests

# Read the corrupted data.
with open("drifted_logs.json", "r") as file:
    quarantined_data = file.read()

# Define the Agentic prompt.
healing_prompt = f"""
You are a strict data transformation API. 
Remove "internal_debug_flag" completely.
Change "risk_score" from "HIGH_CONFIDENCE" to 0.95.
Output ONLY a JSON array.

RAW INPUT:
{quarantined_data}
"""

payload = {
    "model": "llama3:latest",
    "messages": [
        {"role": "system", "content": "You are a strict JSON-only data transformer."},
        {"role": "user", "content": healing_prompt}
    ],
    "stream": False,
    "format": "json"
}

print("Initiating agentic healing process. Sending payload to local LLM...")
response = requests.post("http://localhost:11434/api/chat", json=payload)
response.raise_for_status()
raw_llm_output = response.json().get('message', {}).get('content')

try:
    start_idx = raw_llm_output.find('[')
    end_idx = raw_llm_output.rfind(']') + 1
    json_str = raw_llm_output[start_idx:end_idx]
    healed_json = json.loads(json_str)

    # THE VALIDATOR (Deterministic Fallback)
    # We check the LLM's homework. If it was lazy, Python enforces the schema.
    llm_failed = False
    for record in healed_json:
        # Check for forbidden columns
        if "internal_debug_flag" in record:
            del record["internal_debug_flag"]
            llm_failed = True
        
        # Check for improper type coercions
        if "violation" in record and isinstance(record["violation"].get("risk_score"), str):
            record["violation"]["risk_score"] = 0.95
            llm_failed = True
    
    if llm_failed:
        print("WARNING: Local LLM was lazy. Deterministic fallback applied to enforce schema.")
    else:
        print("SUCCESS: Local LLM successfully healed the schema on its own.")

except (ValueError, json.JSONDecodeError) as e:
    print(f"Data parsing failed. Raw LLM output:\n{raw_llm_output}")
    raise e

# Save the guaranteed clean data.
with open("healed_logs.json", "w") as file:
    json.dump(healed_json, file, indent=2)

print("Healing complete. Output saved to healed_logs.json.")