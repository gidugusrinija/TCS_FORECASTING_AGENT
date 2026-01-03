import json
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.agent import get_agent_executor

app = FastAPI(title="TCS Financial Forecasting Agent")


def log_request_to_db(db: Session, query: str, response_str: str, structured_metrics: dict = None):
    try:
        db_log = models.RequestLog(
            query=query,
            raw_response=response_str,
            structured_metrics=structured_metrics
        )
        db.add(db_log)
        db.commit()
    except Exception as e:
        print(f"Error logging to DB: {e}")


@app.post("/forecast", response_model=schemas.ForecastResponse)
async def generate_forecast(
        request: schemas.ForecastRequest,
        background_tasks: BackgroundTasks,
        db: Session = Depends(get_db)
):
    """
    Generates a financial forecast for the given company using an AI Agent.
    """
    try:
        agent_executor = get_agent_executor()

        # Construct the query for the agent
        # We explicitly ask for JSON format in the input if the prompt didn't handle it strongly enough.
        # But the system prompt already does.
        query = f"Analyze the financial outlook for {request.company_name} based on the provided documents. Return the result as a VALID JSON object with keys: 'summary', 'key_metrics', 'trends', 'risks', 'outlook'."

        result = await agent_executor.ainvoke({"input": query})
        output_str = result.get("output", "")

        # Attempt to parse JSON
        # The LLM might output text with ```json ... ``` code blocks.
        clean_output = output_str
        if "```json" in clean_output:
            clean_output = clean_output.split("```json")[1].split("```")[0].strip()
        elif "```" in clean_output:  # generic code block
            clean_output = clean_output.split("```")[1].split("```")[0].strip()

        try:
            forecast_data = json.loads(clean_output)
        except json.JSONDecodeError:
            # Fallback if not valid JSON: wrap the text content
            forecast_data = {"raw_analysis": output_str, "error": "Could not parse structured JSON from agent output."}

        # Log to DB in background
        background_tasks.add_task(log_request_to_db, db, query, output_str, forecast_data)

        return schemas.ForecastResponse(
            company_name=request.company_name,
            forecast_data=forecast_data
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
