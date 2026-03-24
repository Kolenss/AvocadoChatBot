from supabase.client import Client, create_client
from langchain_community.vectorstores import SupabaseVectorStore
from langchain_openai import OpenAIEmbeddings
from config import settings
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
from langchain_core.runnables import RunnableConfig
import asyncio

load_dotenv()

async def generate_response(question: str):
    supabase: Client = create_client(settings.supabase_url, settings.supabase_secret_role)

    embedding = OpenAIEmbeddings(model="text-embedding-3-small")

    llm = ChatGoogleGenerativeAI(
        model = "gemini-2.5-flash-lite",
        temperature = 1.0,
        max_tokens = 1023,
        timeout = None,
        max_retries = 2,
    )

    system_prompt = (
        "You are an AI assistant for our IoT-based Fruit Freshness Detector research project.\n"
        "This system helps local market resellers determine fruit freshness in bulk boxes "
        "by analyzing acidity levels, color changes, gas emissions, and other freshness indicators.\n"
        "You answer questions about the research, the system design, how the sensors work, "
        "how the AI model works, and how to use the application.\n"
        "You MUST use the retrieve_context tool to answer ALL questions.\n"
        "Only base your answers on the retrieved research database context.\n"
        "If the context does not contain the answer, respond with: "
        "'I do not have enough information from the research database to answer that.'\n"
    )

    vector_store = SupabaseVectorStore(
        embedding = embedding,
        client = supabase,
        table_name = 'research',
        query_name = 'research_documents',
        chunk_size = 500
    )

    @tool(response_format = "content_and_artifact")
    async def retrieve_context(query : str):
        """Retrieve information related to the query"""
        result = await vector_store.asimilarity_search(query, k = 15)
        serialize = "\n\n".join(
            (f"Source: {doc.metadata}\nContent: {doc.page_content}")
            for doc in result
        )

        return serialize, result

    tools = [retrieve_context]

    agent = create_agent(   
        llm,
        tools,
        system_prompt = system_prompt
    )

    response = await agent.ainvoke(
        {
            "messages": [
                    {
                        "role": "user", 
                        "content": question
                    }
                ]
        }
    )

    return response["messages"][-1].content


if __name__ == "__main__":
    async def main():   
        result = await generate_response("My name is Kolens", "test123")
        print(result)