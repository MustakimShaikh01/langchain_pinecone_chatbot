import os
import uuid
from typing import List, Optional

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_pinecone import PineconeVectorStore
from langchain_core.documents import Document
from pinecone import Pinecone, ServerlessSpec

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENVIRONMENT = os.getenv("PINECONE_ENVIRONMENT", "gcp-starter")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME", "chatbot-memory")
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-4o-mini")

if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY is not set")

if not PINECONE_API_KEY:
    raise RuntimeError("PINECONE_API_KEY is not set")

pc = Pinecone(api_key=PINECONE_API_KEY)

# Create index if it does not exist (serverless)
if PINECONE_INDEX_NAME not in [idx["name"] for idx in pc.list_indexes()]:
    pc.create_index(
        name=PINECONE_INDEX_NAME,
        dimension=1536,
        metric="cosine",
        spec=ServerlessSpec(cloud="aws", region="us-east-1"),
    )

embeddings = OpenAIEmbeddings()
vectorstore = PineconeVectorStore.from_existing_index(
    index_name=PINECONE_INDEX_NAME, embedding=embeddings
)

llm = ChatOpenAI(model=MODEL_NAME, temperature=0.2)

class ChatRequest(BaseModel):
    session_id: Optional[str] = Field(
        default=None, description="Client-generated or server-generated session id"
    )
    message: str

class ChatResponse(BaseModel):
    session_id: str
    reply: str
    used_memory: List[str]

app = FastAPI(title="LangChain + Pinecone Chatbot with Memory")

origins = [
    origin.strip()
    for origin in os.getenv(
        "ALLOWED_ORIGINS",
        "http://localhost:5173,http://localhost:5500,http://127.0.0.1:5500",
    ).split(",")
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    session_id = req.session_id or str(uuid.uuid4())

    user_doc = Document(
        page_content=req.message, metadata={"session_id": session_id, "role": "user"}
    )
    vectorstore.add_documents([user_doc])

    memory_docs = vectorstore.similarity_search(
        f"Conversation context for session {session_id}",
        k=5,
        filter={"session_id": {"$eq": session_id}},
    )

    memory_texts = [d.page_content for d in memory_docs]

    system_prompt = (
    "You are a helpful AI assistant with long-term memory. "
    "You are chatting with a user. Use the memory below to stay consistent.\n\n"
    "MEMORY:\n" + "\n".join(f"- {t}" for t in memory_texts)
   )



    messages = [
        ("system", system_prompt),
        ("user", req.message),
    ]

    result = llm.invoke(messages)
    reply = result.content if hasattr(result, "content") else str(result)

    assistant_doc = Document(
        page_content=reply,
        metadata={"session_id": session_id, "role": "assistant"},
    )
    vectorstore.add_documents([assistant_doc])

    return ChatResponse(session_id=session_id, reply=reply, used_memory=memory_texts)
