import os
from typing import List

from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_openai import ChatOpenAI
from langchain_community.tools.convert_to_openai import format_tool_to_openai_function

from app.config import settings
from app.tools.financial_tool import FinancialDataExtractorTool
from app.tools.qualitative_tool import QualitativeAnalysisTool

def get_agent_executor():
    # 1. Initialize LLM
    # Using GPT-4 class model for better reasoning on financial data
    llm = ChatOpenAI(
        api_key=settings.OPENAI_API_KEY, 
        model="gpt-4-0125-preview", 
        temperature=0
    )

    # 2. Prepare Tools
    # Detect files in data directory
    # Detect files in data directory
    # Use absolute path to ensure robustness relative to execution directory
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, "data")
    
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        
    transcript_files = [
        os.path.join(data_dir, f) 
        for f in os.listdir(data_dir) 
        if f.endswith(".txt") or f.endswith(".md")
    ]
    
    pdf_files = [
        os.path.join(data_dir, f) 
        for f in os.listdir(data_dir) 
        if f.endswith(".pdf")
    ]
    
    # Initialize tools with found files
    qualitative_tool = QualitativeAnalysisTool(file_paths=transcript_files)
    financial_tool = FinancialDataExtractorTool()
    
    tools = [qualitative_tool, financial_tool]
    
    # 3. Create Prompt
    # We define the system prompt explicitly to avoid relying on external hub
    system_prompt = f"""You are an expert Financial Analyst at Tata Consultancy Services (TCS).
Your task is to generate a reasoned, qualitative forecast for the future business outlook.

You have access to the following financial documents in the '{data_dir}' directory:
PDF Reports: {', '.join(pdf_files) if pdf_files else 'None found'}
Transcripts: {', '.join(transcript_files) if transcript_files else 'None found'}

Instructions:
1. Use the `financial_data_extractor` to extract key metrics (Revenue, Net Profit, Operating Margin) from the PDF reports.
2. Use the `qualitative_analysis_tool` to analyze the earnings call transcripts. Look for:
   - Recurring themes
   - Management sentiment
   - Forward-looking statements
3. Synthesize the findings into a structured JSON output.

Do not make up text. Base your analysis ONLY on the provided documents.
"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("user", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    # 4. Create Agent
    agent = create_openai_tools_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    return agent_executor
