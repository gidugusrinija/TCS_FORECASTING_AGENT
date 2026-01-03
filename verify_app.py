from fastapi.testclient import TestClient
from app.main import app
from unittest.mock import MagicMock, patch, AsyncMock
import json

# Initialize TestClient
client = TestClient(app)

def test_forecast_endpoint():
    print("Testing /forecast endpoint...")
    
    # Mock the AgentExecutor to avoid real LLM calls during automated verification
    with patch("app.main.get_agent_executor") as mock_get_executor:
        # Create a mock agent executor
        mock_executor = MagicMock()
        
        # Mock the ainvoke method to return a fake JSON string
        fake_output = json.dumps({
            "summary": "TCS is doing well.",
            "key_metrics": {"Revenue": "10B"},
            "trends": ["AI adoption"],
            "risks": [],
            "outlook": "Positive"
        })
        
        # Async mock for awaitable calling
        mock_executor.ainvoke = AsyncMock(return_value={"output": fake_output})
        mock_get_executor.return_value = mock_executor
        
        # Make request
        response = client.post("/forecast", json={"company_name": "TCS"})
        
        # Print response for debugging
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        assert response.status_code == 200
        data = response.json()
        assert data["company_name"] == "TCS"
        assert data["forecast_data"]["summary"] == "TCS is doing well."
        print("TEST PASSED: /forecast endpoint works correctly.")


if __name__ == "__main__":
    try:
        test_forecast_endpoint()
    except ImportError:
        print("Missing dependencies for testing (httpx). Please install them.")
    except Exception as e:
        print(f"TEST FAILED: {e}")
