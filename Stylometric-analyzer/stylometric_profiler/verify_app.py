import subprocess
import time
import requests
import sys
import os

def verify():
    print("Starting server...")
    # Start server in background
    process = subprocess.Popen(
        ["./venv/bin/python", "-m", "uvicorn", "app.main:app", "--port", "8001"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd="/Users/mac/.gemini/antigravity/playground/glacial-lagoon/stylometric_profiler"
    )
    
    try:
        # Wait for server to start
        time.sleep(5)
        
        url = "http://localhost:8001/analyze"
        data = {
            "text_input": "This is a suspicious email. Please verify your account immediately.",
            "api_key": "test_key"
        }
        
        print(f"Sending request to {url}...")
        response = requests.post(url, data=data)
        
        if response.status_code == 200:
            print("Response received: 200 OK")
            if "Analysis Report" in response.text and "AI Author Profile" in response.text:
                print("Verification SUCCESS: Report generated correctly.")
            else:
                print("Verification FAILED: Response content missing expected strings.")
                print(response.text[:500])
        else:
            print(f"Verification FAILED: Status code {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"Verification ERROR: {e}")
    finally:
        print("Stopping server...")
        process.terminate()
        process.wait()

if __name__ == "__main__":
    verify()
