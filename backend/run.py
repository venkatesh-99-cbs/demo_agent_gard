import sys
import os

# Ensure the root of the repository is in python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import uvicorn

if __name__ == "__main__":
    print("🚀 Launching AgentShield AI FastAPI Backend on http://localhost:8000...")
    # Add PYTHONPATH env var when calling uvicorn or run it directly
    os.environ["PYTHONPATH"] = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=True)
