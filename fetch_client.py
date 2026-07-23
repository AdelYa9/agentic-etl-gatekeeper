# Line 1: Import the requests library to handle HTTP network communication.
import requests
# Line 2: Import the json library to nicely format your console output.
import json

# Line 3: Define the endpoint pointing to the custom server you just spun up.
url = "http://localhost:8080"

# Line 4: Open the payload dictionary representing your massive data filter.
payload = {
    # Line 5: Specify the exact target table for the extraction.
    "target_table": "moderation_events",
    # Line 6: Define the schema version to ensure deterministic profiling later.
    "schema_version": "v1.2",
    # Line 7: Open a nested dictionary for the highly specific data filters.
    "filters": {
        # Line 8: Define an array of severe violation types to isolate.
        "violation_types": ["hate_speech", "bot_network"],
        # Line 9: Define a nested dictionary for the risk severity range (high confidence only).
        "risk_severity": {"min_score": 0.85, "max_score": 1.0}
    # Line 10: Close the nested filters dictionary.
    }
# Line 11: Close the main payload dictionary.
}

# Line 12: Execute the extraction using the explicit "QUERY" verb, securely passing the JSON body.
response = requests.request("QUERY", url, json=payload)

# Line 13: Safety check: halts the script gracefully if the mock server crashed or rejected the request.
response.raise_for_status()

# Line 14: Extract the echoed JSON data from the server's response.
echoed_data = response.json()

# Line 15: Print the HTTP status code to confirm the network connection succeeded.
print(f"Status: {response.status_code}")
# Line 16: Print the echoed method to definitively prove the server recognized the new verb.
print(f"Method Received by Server: {echoed_data.get('method_received')}")
# Line 17: Print the safely returned JSON payload, using indent=2 to verify the nesting survived.
print(f"Payload Received:\n{json.dumps(echoed_data.get('data_received'), indent=2)}")