# 🛡️ Agentic Data Pipeline: Safe-Fetch & Heal

An autonomous, self-healing data pipeline that simulates the new HTTP `QUERY` protocol for extraction, uses local Large Language Models (LLMs) to detect upstream schema drift, quarantines corrupted payloads, and repairs the data before it ever reaches production. 

Built with **Python**, **dlt (Data Load Tool)**, **DuckDB**, and **Llama 3 (via Ollama)**.

## 🚀 Overview

Modern data pipelines frequently crash—or worse, silently corrupt production tables—when upstream APIs unexpectedly change their data shapes (schema drift). Furthermore, traditional REST API extraction is evolving, with the HTTP `QUERY` method emerging to allow secure, cacheable requests with complex payload bodies. 

Because most live production APIs do not yet support the HTTP `QUERY` protocol, this project simulates a forward-looking architecture. It utilizes a local mock server to execute the `QUERY` fetch, and implements a strict **Write-Audit-Publish (WAP)** architecture powered by an "Agentic" decision engine. 

When upstream data changes, the pipeline halts, actively heals the payload using an LLM paired with a deterministic Python validator, and safely deploys the fix with **zero production downtime and zero human intervention.**

## 🏗️ Architecture & Tech Stack

*   **Extraction (Mock Server & `dlt`):** A custom local server mocks the upcoming HTTP `QUERY` protocol for data ingestion. `dlt` dynamically flattens the nested JSON payloads and infers schemas on the fly, preventing extraction crashes during API mutations.
*   **Data Warehouse (DuckDB):** Provides a strict isolation layer. Data lands in an ephemeral `staging_moderation` schema so production is never exposed to unvalidated records.
*   **The Brains (Llama 3 8B):** Runs locally via Ollama to perform two highly constrained tasks:
    *   **The Agentic Gate:** Evaluates DuckDB staging metadata against a strict baseline to detect drift.
    *   **The Agentic Healer:** Parses and repairs the raw JSON payload when drift is detected.
*   **The Orchestrator (Python):** Acts as the pipeline controller and Database Administrator (DBA). It enforces a **Validator Pattern** to verify the LLM's output, forcefully rebuilds staging schemas, and merges approved data into production.

## 🔄 The Data Lifecycle

This pipeline executes a completely autonomous loop:

1.  **Mock Extraction:** The pipeline fetches corrupted API data using a simulated HTTP `QUERY` request from the local mock server.
2.  **Write (Staging):** `dlt` ingests the payload into an isolated staging schema.
3.  **Audit (The Gate):** Llama 3 inspects the staging schema metadata. If it detects unexpected columns or data type collisions, it flags the data as `QUARANTINED`.
4.  **Agentic Healing:** The raw JSON payload is routed to the LLM for repair. A deterministic Python fallback verifies the LLM successfully enforced the target schema.
5.  **Wipe & Reload:** The orchestrator programmatically drops the corrupted staging schema to clear the pipeline's memory, then reloads the pristine, healed data.
6.  **Re-Audit:** The Gate checks the new staging schema. Finding a perfect match, it returns `APPROVED`.
7.  **Publish (Production):** The clean data is securely merged into the live `prod_moderation` table.

## 🛠️ Local Setup & Execution

### Prerequisites
*   Python 3.9+
*   [Ollama](https://ollama.com/) installed locally with the Llama 3 model.

### Installation
1. Clone this repository.
2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Pipeline (Dual-Terminal Setup)

Because this project simulates the HTTP `QUERY` protocol, you must run the mock server and the pipeline orchestrator simultaneously.

**Terminal 1: Spin up the Mock API Server**
   ```bash
   python mock_server.py
   ```

**Terminal 2: Execute the Pipeline**
Leave the server running in Terminal 1, open a new terminal, and run the end-to-end simulation (Fetch -> Drift Injection -> Quarantine -> Healing -> Publishing):
   ```bash
   python run_pipeline.py
   ```

### Expected Output
Terminal 2 will stream the entire pipeline lifecycle, culminating in a successful publication to production and a tabular printout of the healed records from DuckDB.

## 🔒 Security & Safety Note
This architecture strictly contains the LLM's "blast radius." 
*   **No Credentials:** The architecture runs fully locally, requiring no external API keys or cloud tokens. 
*   **No System Permissions:** The LLM has zero database credentials and no ability to execute SQL `DROP` or `ALTER` commands. It operates strictly as a text-to-text transformation engine, while deterministic Python logic controls all state changes and infrastructure execution.