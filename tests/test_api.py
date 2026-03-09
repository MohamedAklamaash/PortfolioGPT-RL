#!/usr/bin/env python3
"""Test API server."""
import requests
import time
import subprocess
import signal
import os

def test_api():
    base_url = "http://localhost:8000"
    
    print("Testing API endpoints...")
    
    # Wait for server to be ready
    time.sleep(2)
    
    # Test health
    print("\n1. Health check:")
    resp = requests.get(f"{base_url}/health")
    print(f"   Status: {resp.status_code}")
    print(f"   Response: {resp.json()}")
    
    # Test metrics
    print("\n2. Portfolio metrics:")
    resp = requests.get(f"{base_url}/portfolio/metrics")
    print(f"   Status: {resp.status_code}")
    print(f"   Response: {resp.json()}")
    
    # Test step execution
    print("\n3. Execute trading step:")
    resp = requests.post(f"{base_url}/trading/step")
    print(f"   Status: {resp.status_code}")
    data = resp.json()
    print(f"   Step: {data.get('step')}")
    print(f"   Portfolio value: ${data.get('portfolio_value', 0):,.2f}")
    
    # Test history
    print("\n4. Portfolio history:")
    resp = requests.get(f"{base_url}/portfolio/history")
    print(f"   Status: {resp.status_code}")
    history = resp.json().get('history', [])
    print(f"   History entries: {len(history)}")
    
    print("\n✓ API tests complete")

if __name__ == "__main__":
    print("Starting API server...")
    
    # Start server in background
    server = subprocess.Popen(
        ["uvicorn", "api.server:app", "--host", "0.0.0.0", "--port", "8000"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        preexec_fn=os.setsid
    )
    
    try:
        test_api()
    finally:
        print("\nStopping server...")
        os.killpg(os.getpgid(server.pid), signal.SIGTERM)
