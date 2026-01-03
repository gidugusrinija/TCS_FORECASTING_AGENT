# TCS Financial Forecasting Agent

A FastAPI-based AI agent designed to generate qualitative financial forecasts for Tata Consultancy Services (TCS) by analyzing financial reports (PDFs) and earnings call transcripts (Text) using RAG and LLMs.

## Project Overview
This agent automates the process of financial analysis. It:
1.  **Extracts key metrics** (Revenue, Net Profit, Operating Margin) from PDF reports using a custom `FinancialDataExtractorTool`.
2.  **Analyzes sentiment and themes** from earnings call transcripts using a `QualitativeAnalysisTool` powered by RAG (ChromaDB + OpenAI).
3.  **Synthesizes** a structured forecast using GPT-4.
4.  **Exposes** the results via a FastAPI endpoint (`/forecast`) and logs all requests to a MySQL database.

## Architecture
- **Backend**: FastAPI
- **LLM Orchestration**: LangChain
- **Database**: MySQL (for logging)
- **Vector Store**: ChromaDB
- **LLM Provider**: OpenAI (GPT-4)

## Agent & Tool Design
- **FinancialDataExtractorTool**: Uses `pypdf` to read financial statements and extracts specific hard metrics via regex/parsing.
- **QualitativeAnalysisTool**: Ingests transcript text, treats them as chunks in a vector store, and allows the agent to perform semantic search to answer questions about management sentiment and outlook.
- **Agent**: An OpenAI Tools Agent that autonomously decides which tool to use based on the user's request.

## Setup Instructions

### Prerequisites
- Python 3.10+
- MySQL Server 8.0
- OpenAI API Key

### Installation
1.  **Clone the repository**:
    ```bash
    git clone <repo-url>
    ```

2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure Environment**:
    Create a `.env` file in the root directory:
    ```env
    DB_USER=root
    DB_PASSWORD=yourpassword
    DB_HOST=localhost
    DB_PORT=3306
    DB_NAME=tcs_forecasting
    LLM_PROVIDER=openai
    OPENAI_API_KEY=sk-your-key
    ```

4.  **Initialize Database**:
    ```bash
    python init_db.py
    ```

5.  **Prepare Data**:
    Place your financial PDFs and transcript text files in the `data/` directory.
    - `data/TCS_Q3_2024.pdf`
    - `data/TCS_Q3_Earnings_Call.txt`

## How to Run
Start the FastAPI server:
```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

### API Usage
**Endpoint**: `POST /forecast`

**Request**:
```json
{
  "company_name": "TCS"
}
```

**Response**:
```json
{
  "company_name": "TCS",
  "forecast_data": {
    "summary": "...",
    "key_metrics": { ... },
    "trends": [ ... ],
    "risks": [ ... ],
    "outlook": "..."
  },
  "status": "success"
}
```
