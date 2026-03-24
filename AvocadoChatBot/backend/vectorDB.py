from supabase.client import Client, create_client
from langchain_community.vectorstores import SupabaseVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from config import settings
from dotenv import load_dotenv

load_dotenv()

supabase: Client = create_client(settings.supabase_url, settings.supabase_secret_role)

# char_files = [
#     "characters/hansai.pdf",
#     "characters/chatjpt.pdf",
#     "characters/hannai.pdf",
#     "characters/jeminai.pdf",
#     "characters/pasadnabo.pdf"
# ]

# char_documents = []

# for files in char_files:
#     load = PyPDFLoader(files)
#     documents = load.load()
#     char_documents.extend(documents)


load = PyPDFLoader("research.pdf")
documents = load.load()
split_text = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=50)
docs = split_text.split_documents(documents)

embedding = OpenAIEmbeddings(model="text-embedding-3-small")

vector_store = SupabaseVectorStore.from_documents(
    docs,
    embedding,
    client = supabase,
    table_name = 'research',
    query_name = 'research_documents',
    chunk_size = 500
)

