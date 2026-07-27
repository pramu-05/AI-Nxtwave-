from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.database.base import SessionLocal
from src.database.models import QueryMetric, SessionRecord
from src.rag.qa_chain import RAGQuestionAnswering
from src.vector_store.manager import VectorStoreManager

router = APIRouter(prefix="/search", tags=["Search & QA"])
vector_store = VectorStoreManager(persist_dir="./data/vector_db")
rag = RAGQuestionAnswering(vector_store)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/semantic")
async def semantic_search(query: str, db: Session = Depends(get_db)):
    result = vector_store.search(query, top_k=4)
    return {"query": query, "results": result}


@router.post("/keyword")
async def keyword_search(query: str, db: Session = Depends(get_db)):
    results = []
    for chunk in vector_store._documents:
        if query.lower() in chunk["text"].lower():
            results.append({
                "text": chunk["text"],
                "metadata": {
                    "doc_id": chunk["doc_id"],
                    "page_number": chunk["page_number"],
                },
            })
    return {"query": query, "results": results[:5]}


@router.post("/qa")
async def ask_question(query: str, session_id: str = "default", db: Session = Depends(get_db)):
    session = db.query(SessionRecord).filter(SessionRecord.session_id == session_id).first()
    if session is None:
        session = SessionRecord(session_id=session_id, history="")
        db.add(session)
        db.commit()
        db.refresh(session)

    response = rag.answer_question(query, session.history)
    db.add(QueryMetric(session_id=session_id, query_text=query, doc_id=response["citations"][0]["document"] if response["citations"] else None))
    session.history = f"{session.history}\nUser: {query}\nAssistant: {response['answer']}"
    db.commit()
    return response
