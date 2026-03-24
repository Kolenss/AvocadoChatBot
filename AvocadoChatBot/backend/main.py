from supabase.client import Client, create_client
from langchain_community.vectorstores import SupabaseVectorStore
from langchain_openai import OpenAIEmbeddings
from config import settings
from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from ragAgent import generate_response

app = FastAPI()

load_dotenv()

@app.get("/")
async def root():
    return {"Hello World"}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  
    allow_methods=["*"],
    allow_headers=["*"],
)

class Message(BaseModel):
    message: str

@app.post("/ask_hans")
async def get_query(message: Message):
    
    response = await generate_response(message.message)

    # response = vector_store.similarity_search(
    #     query,
    #     filter={"source" : char_file},
    #     k=4
    # )
    # return {
    #     "response": response
    # }
    print(f"response:{response}")
    return response

    
    

