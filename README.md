# Secure RAG System

A question-answering system that answers cybersecurity questions using your own documents. Built with multiple security layers to prevent prompt injection attacks and keep responses on-topic.

## How It Works

```
User Query
    ↓
Rule-Based Filter (blocks obvious injection patterns)
    ↓
LLM Classifier (detects sophisticated attacks)
    ↓
Vector Search (finds relevant documents)
    ↓
Similarity Check (rejects if too far from knowledge base)
    ↓
Response Generation (strict prompt prevents override)
    ↓
Answer + Sources + Confidence Score
```

The system searches your documents, finds the most relevant chunks, and uses them to generate an answer. If the query looks suspicious or doesn't match your knowledge base, it gets rejected.

## Architecture

**Backend:** FastAPI + Python
- RAG pipeline with FAISS vector search
- Google Gemini for embeddings and generation
- Multi-layer security validation
- In-memory metrics tracking

**Frontend:** React + Vite
- Chat interface with real-time feedback
- Security classification indicators
- Performance metrics display

**Data Flow:**
1. Documents (PDF/text) → Chunked into 400-char pieces
2. Chunks → Embedded with Gemini → Stored in FAISS index
3. Query → Embedded → Search index → Retrieve top 3 chunks
4. Chunks + Query → Gemini → Generate answer

## Key Design Decisions

**Why 5 security layers?**
Prompt injection is hard to defend against. One layer isn't enough - attackers find bypasses. Multiple layers mean even if one fails, others catch it. Rule-based is fast and cheap, LLM classification catches sophisticated attempts, and similarity threshold ensures semantic relevance.

**Why FAISS instead of Pinecone/Weaviate?**
Simplicity. FAISS runs locally with no external dependencies or API costs. It's fast enough for small-to-medium knowledge bases (up to ~10k documents). For larger scale, you'd migrate to a managed vector DB.

**Why Gemini?**
Free tier is generous, responses are fast, and quality is good. One API key for everything. OpenAI would work too but costs more. Local models need GPUs and are slower.

**Why similarity threshold of 0.70?**
Creates a boundary around your knowledge base. If a query is too different from your documents, the system won't try to answer it. Prevents hallucination. You can tune this - lower (0.60) is more permissive, higher (0.80) is stricter.

**Why no conversation memory?**
Keeps it simple. Each query is independent, which makes the API stateless and easier to scale. For a Q&A system, this works fine. If you need multi-turn conversations, you'd add session storage.

## Tradeoffs

**Security vs Speed:** Each security layer adds ~50-200ms. Total response time is 1-2 seconds. We chose security over speed since accuracy matters more than instant responses.

**Strictness vs Flexibility:** The system rejects borderline questions to avoid hallucination. Some valid questions might get blocked. You can adjust the similarity threshold based on your tolerance for false positives.

**Simplicity vs Scale:** FAISS and in-memory metrics work great for MVPs but don't scale to millions of users. That's fine - you can migrate to Pinecone and Redis later if needed.

**Cost vs Quality:** Two LLM calls per query (classification + generation) costs more than one, but catching injection attempts is worth it. Classification is cheap anyway (~10 tokens).

## Limitations

**Scale:** Handles ~10k documents and ~60 requests/minute. Not built for millions of users or documents.

**Security:** Multi-layer defense is strong but not perfect. Determined attackers might find novel bypasses.

**No Auth:** Anyone can hit the API. The `/ingest` endpoint is especially dangerous without authentication.

**No Memory:** Can't have conversations. Each question is isolated.

**Metrics Reset:** Metrics are in-memory and disappear on restart.

**English Only:** Optimized for English documents and queries.

**Static Knowledge:** After ingestion, the knowledge base is frozen. Updates require full re-indexing.

**Chunking Issues:** Fixed 400-char chunks sometimes split related information awkwardly.

## Quick Start

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add your GOOGLE_API_KEY to .env
python -m backend.scripts.ingest
uvicorn backend.app:app --reload

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`

