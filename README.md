# Chatbot with Long-Term Memory (LangChain + Pinecone)

Hi, I'm Mustakim 👋

This project is a **full-stack AI chatbot** that:
- Uses **LangChain + OpenAI** for conversation
- Stores long-term memory in **Pinecone vector DB**
- Exposes a simple **FastAPI backend** and a **vanilla JS frontend chat UI**

It’s designed to showcase skills needed for a **Full Stack Developer (AI Integration + Module Training Specialist)** role:
- End-to-end API design (FastAPI)
- AI model integration (LangChain + OpenAI)
- Vector database usage (Pinecone)
- Frontend integration with a REST API
- Clean project structure and environment-based config

---

## 1. Tech Stack

**Backend**
- Python 3.10+
- FastAPI
- Uvicorn
- LangChain (langchain, langchain-openai, langchain-pinecone, langchain-core)
- Pinecone (pinecone-client)
- python-dotenv

**Frontend**
- Plain HTML, CSS, JavaScript
- Fetch API to call `/chat` endpoint

---

## 2. Project Structure

```text
langchain_pinecone_chatbot/
  README.md
  backend/
    app.py
    requirements.txt
    .env.example
  frontend/
    index.html
    style.css
    main.js
```

---

## 3. Environment Variables

Create `backend/.env` based on `.env.example`:

```env
OPENAI_API_KEY=your_openai_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_INDEX_NAME=chatbot-memory
PINECONE_ENVIRONMENT=your_pinecone_environment  # e.g. gcp-starter
MODEL_NAME=gpt-4o-mini
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:5500,http://127.0.0.1:5500
```

> **Note:** You must create a Pinecone index manually named `chatbot-memory` (or update `PINECONE_INDEX_NAME`) with a dimension matching OpenAI embedding model used by LangChain (e.g. 1536 for `text-embedding-3-small`).

---

## 4. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # then edit with your keys
uvicorn app:app --reload --port 8001
```

Backend will run at: `http://localhost:8001`

---

## 5. Frontend Setup

This is just static HTML/JS.

Option 1 – open directly:
- Open `frontend/index.html` in a browser with a small static server:

```bash
cd frontend
python -m http.server 5173
```

Then open: `http://localhost:5173`

> Make sure `ALLOWED_ORIGINS` in `.env` contains this origin.

---

## 6. How It Works (High Level)

1. Frontend sends `POST /chat`:
   ```json
   {
     "session_id": "some-user-id",
     "message": "Hello, who are you?"
   }
   ```
2. Backend:
   - Embeds the new message with **OpenAIEmbeddings**
   - Stores it as a document in **Pinecone** with `session_id` metadata
   - Retrieves previous relevant messages for that `session_id`
   - Builds a context prompt from retrieved memory
   - Calls `ChatOpenAI` to generate a response
   - Returns the assistant reply

3. Frontend displays the chat history with user and bot messages.

---

## 7. What This Project Demonstrates for the Job

- **Full Stack Development**  
  - FastAPI backend + JS frontend connection
  - Clear separation between API and UI

- **AI Integration & Model Handling**
  - Integration with **OpenAI** via **LangChain**
  - Long-term memory implementation using **Pinecone VectorStore**

- **Automation & API Orchestration**
  - Clean `/chat` endpoint, request/response validation with Pydantic

- **Data & Training Modules**
  - Storing conversational history as documents
  - Retrieval-based context building (a simple form of RAG for conversations)

You can show this in interview as:  
> “I built a LangChain + Pinecone chatbot with persistent memory across sessions, wired into a small web-based chat UI using FastAPI as the backend.”

---

## 8. Sample Prompt to Demo

> “You are my personal career mentor. Remember all my previous answers and questions and help me prepare for full-stack AI roles.”

Then start chatting and refresh the page – as long as you reuse the same `session_id`, the bot can recall previous context via Pinecone.

---

## 9. Run Summary

```bash
# backend
cd backend
uvicorn app:app --reload --port 8001

# frontend
cd ../frontend
python -m http.server 5173
```

Then open the browser → `http://localhost:5173` and start chatting 🚀
