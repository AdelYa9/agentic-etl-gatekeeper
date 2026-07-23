# Import built-in modules for system operations and process management
import os
import glob
import subprocess
import sys
import shutil
import time
# Import duckdb to execute DBA commands directly
import duckdb

def run_script(script_name):
    """Executes a script blindly and prints output."""
    print(f"\n[{script_name}] Executing...")
    subprocess.run([sys.executable, script_name], check=True)

def run_gate():
    """Executes the gate, captures the output, and returns True if APPROVED."""
    print(f"\n[agentic_gate.py] Auditing Staging Schema...")
    result = subprocess.run([sys.executable, "agentic_gate.py"], capture_output=True, text=True, check=True)
    print(result.stdout)
    
    if "APPROVED: Schema matches expected profile." in result.stdout:
        return True
    return False

print("=== SAFE-FETCH & HEAL: END-TO-END ORCHESTRATION ===\n")

# --- PHASE 0: CLEANUP ---
db_files = glob.glob("trust_and_safety_pipeline.duckdb*")
for file in db_files:
    os.remove(file)
# Wipe any lingering state folders
shutil.rmtree(".dlt", ignore_errors=True)

# --- PHASE 1: HTTP QUERY MOCK SERVER ---
print("\n--- PHASE 1: Simulating HTTP QUERY Fetch ---")
print("\n[mock_server.py] Spinning up background API server...")
# Use Popen to run the server in the background without blocking the pipeline
server_process = subprocess.Popen(
    [sys.executable, "mock_server.py"], 
    stdout=subprocess.DEVNULL, 
    stderr=subprocess.DEVNULL
)

# Pause for 2 seconds to ensure the server has time to bind to the port
time.sleep(2)

try:
    # Now that the server is running, trigger the fetch client to grab the payload
    run_script("fetch_client.py")

    # --- PHASE 2: DRIFT & INITIAL AUDIT ---
    print("\n--- PHASE 2: Loading Corrupted Data into Staging ---")
    run_script("load_drift.py")
    is_approved = run_gate()

    # --- PHASE 3: CONDITIONAL HEALING ---
    if not is_approved:
        print("\n--- GATE FAILED: Triggering Agentic Healer ---")
        run_script("heal_pipeline.py")
        
        print("\n--- PHASE 4: Wiping Corrupted Staging & Loading Healed Data ---")
        # Forcefully drop the corrupted schema directly in DuckDB
        try:
            conn = duckdb.connect("trust_and_safety_pipeline.duckdb")
            conn.execute("DROP SCHEMA IF EXISTS staging_moderation CASCADE")
            conn.close()
        except Exception as e:
            print(f"Warning during schema drop: {e}")
            
        # Wipe local state to give dlt complete amnesia
        shutil.rmtree(".dlt", ignore_errors=True)
        
        run_script("load_healed.py")
        
        print("\n--- RE-AUDIT: Triggering Agentic Gate ---")
        is_approved = run_gate()

    # --- PHASE 5: CONDITIONAL PUBLISHING & VERIFICATION ---
    if is_approved:
        print("\n--- PHASE 5: Publishing to Production ---")
        run_script("publish_to_prod.py")
        
        print("\n--- PHASE 6: Verifying Production Data ---")
        run_script("query_prod.py")
        
        print("\n=== PIPELINE EXECUTION COMPLETE: DATA PUBLISHED ===")
    else:
        print("\n=== FATAL ERROR: Healing failed. Pipeline halted to protect production. ===")
        sys.exit(1)

finally:
    # --- TEARDOWN: KILL BACKGROUND SERVER ---
    # The 'finally' block guarantees the port is freed even if the pipeline crashes
    print("\n[mock_server.py] Shutting down background API server...")
    if server_process.poll() is None:
        server_process.terminate()
        server_process.wait()