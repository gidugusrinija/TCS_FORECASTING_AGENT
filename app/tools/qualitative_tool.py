from typing import List, Type, Optional
from pydantic import BaseModel, Field
from langchain.tools import BaseTool
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.llms.base import BaseLLM
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
# from langchain_google_genai import ChatGoogleGenerativeAI # Uncomment if using Gemini
from app.config import settings
import os


class QualitativeAnalysisInput(BaseModel):
    query: str = Field(description="The question or topic to analyze from the earnings transcripts.")


class QualitativeAnalysisTool(BaseTool):
    name: str = "qualitative_analysis_tool"
    description: str = "Performs semantic search and analysis on earnings call transcripts to identify themes and sentiment."
    args_schema: Type[BaseModel] = QualitativeAnalysisInput

    vector_store: Optional[Chroma] = None
    llm: Optional[BaseLLM] = None

    def __init__(self, file_paths: List[str] = None):
        super().__init__()
        self.llm = self._get_llm()
        if file_paths:
            self._initialize_vector_store(file_paths)

    def _get_llm(self):
        # dynamic LLM loading based on settings
        if settings.LLM_PROVIDER == "openai":
            return ChatOpenAI(api_key=settings.OPENAI_API_KEY, model="gpt-4o-mini")  # or gpt-3.5-turbo
        # Add other providers as needed
        return ChatOpenAI(api_key=settings.OPENAI_API_KEY)  # Default

    def _initialize_vector_store(self, file_paths: List[str]):
        documents = []
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)

        for path in file_paths:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    text = f.read()
                    chunks = text_splitter.create_documents([text], metadatas=[{"source": path}])
                    documents.extend(chunks)

        if documents:
            embeddings = OpenAIEmbeddings(api_key=settings.OPENAI_API_KEY)
            self.vector_store = Chroma.from_documents(documents, embeddings)

    def _run(self, query: str) -> str:
        if not self.vector_store:
            return "Error: No transcripts loaded or vector store not initialized."

        retriever = self.vector_store.as_retriever(search_kwargs={"k": 3})
        qa_chain = RetrievalQA.from_chain_type(llm=self.llm, chain_type="stuff", retriever=retriever)

        return qa_chain.invoke(query)["result"]

    async def _arun(self, query: str):
        return self._run(query)
