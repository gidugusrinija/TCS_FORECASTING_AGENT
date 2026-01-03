from typing import Type
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
import pypdf
import re


class FinancialDataExtractorInput(BaseModel):
    file_path: str = Field(description="The absolute path to the financial PDF report")


class FinancialDataExtractorTool(BaseTool):
    name: str = "financial_data_extractor"
    description: str = "Extracts key financial metrics (Total Revenue, Net Profit, Operating Margin) from a financial report PDF."
    args_schema: Type[BaseModel] = FinancialDataExtractorInput

    def _run(self, file_path: str) -> dict:
        """
        Reads a PDF file and extracts financial metrics.
        """
        try:
            text = self._extract_text_from_pdf(file_path)
            metrics = self._extract_metrics(text)
            return metrics
        except Exception as e:
            return {"error": str(e)}

    def _extract_text_from_pdf(self, file_path: str) -> str:
        text = ""
        with open(file_path, 'rb') as file:
            reader = pypdf.PdfReader(file)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        return text

    def _extract_metrics(self, text: str) -> dict:
        # Simplistic regex-based extraction for demonstration. 
        # In a real scenario, this would likely use an LLM or more complex parsing.

        metrics = {}

        # Normalize text for easier searching
        lower_text = text.lower()

        # Example patterns - these would need to be tuned for specific report formats
        # Looking for patterns like "Revenue ... 10,000"

        # Total Revenue
        revenue_match = re.search(r"revenue\s.*?([\d,]+(?:\.\d+)?)", lower_text)
        if revenue_match:
            metrics["total_revenue"] = revenue_match.group(1)
        else:
            metrics["total_revenue"] = "Not found"

        # Net Profit
        profit_match = re.search(r"net profit\s.*?([\d,]+(?:\.\d+)?)", lower_text)
        if profit_match:
            metrics["net_profit"] = profit_match.group(1)
        else:
            metrics["net_profit"] = "Not found"

        # Operating Margin
        margin_match = re.search(r"operating margin\s.*?([\d,]+(?:\.\d+)?)", lower_text)
        if margin_match:
            metrics["operating_margin"] = margin_match.group(1)
        else:
            metrics["operating_margin"] = "Not found"

        return metrics

    async def _arun(self, file_path: str):
        # Async implementation if needed
        return self._run(file_path)
