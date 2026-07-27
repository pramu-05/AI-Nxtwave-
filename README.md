# AI Research & Knowledge Assistant

This project is a FastAPI-based backend for ingesting PDF documents, extracting text, chunking content, indexing it for retrieval, and serving document analysis endpoints.

## Features
- PDF upload and metadata persistence
- Page-based text extraction and chunking
- Lightweight vector-style document indexing
- RAG-style question answering with document context
- Summarization and comparison endpoints
- Analytics and document statistics
- Swagger documentation at `/docs`

## Project architecture
- FastAPI for HTTP endpoints
- SQLAlchemy + SQLite for document metadata
- Custom lightweight vector store for retrieval
- Simple text classifier for document categorization

## Local setup
1. Create and activate a virtual environment:
   - Windows: `python -m venv .venv` then `.venv\Scripts\activate`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Start the API:
   - `uvicorn main:app --reload`
4. Open the docs:
   - `http://127.0.0.1:8000/docs`

## Environment variables
Create a `.env` file using `.env.example` as a template:

```env
OPENAI_API_KEY=your_key_here
VECTOR_DB_DIR=./data/vector_db
MODEL_PATH=./models/tf_classifier.pkl
```

## API highlights
- Upload PDF: `/documents/upload`
- List documents: `/documents/`
- Search documents: `/search/semantic`
- Ask questions: `/search/qa`
- Summarize: `/analysis/summarize`
- Compare documents: `/analysis/compare`
- Analytics: `/analytics/stats`

## Docker
Build and run locally with Docker:

```bash
docker build -t ai-research-assistant .
docker run -p 8000:8000 ai-research-assistant
```

Or use Docker Compose:

```bash
docker-compose up --build
```

## Deployment guidance
A practical deployment path for this assignment is:
- Backend: Render
- Database: Supabase PostgreSQL or Neon
- Vector store: ChromaDB or Qdrant Cloud for production
- Source control: GitHub

Render startup command:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

## GitHub workflow
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<username>/<repo>.git
git push -u origin main
```

## Notes
- The current implementation uses a lightweight built-in retrieval approach and a simple classifier so it runs without external GPU or compiled dependencies.
- Keep secrets out of version control by using `.env` and `.gitignore`.
