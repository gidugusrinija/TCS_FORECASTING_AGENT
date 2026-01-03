from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

class ForecastRequest(BaseModel):
    company_name: str = Field(..., description="Name of the company to forecast (e.g. TCS)")
    # Additional fields could be added here, e.g. specific questions

class ForecastResponse(BaseModel):
    company_name: str
    forecast_data: Dict[str, Any] = Field(..., description="Structured qualitative forecast")
    status: str = "success"
    message: Optional[str] = None
