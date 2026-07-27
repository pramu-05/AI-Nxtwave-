from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from src.database.base import SessionLocal
from src.database.models import DocumentRecord

router = APIRouter(prefix="/analysis", tags=["Analysis"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/summarize")
async def summarize_document(doc_id: str, db: Session = Depends(get_db)):
    record = db.query(DocumentRecord).filter(DocumentRecord.doc_id == doc_id).first()
    if not record:
        return {"error": "Document not found"}
    return {
        "doc_id": doc_id,
        "executive_summary": f"The document {record.file_name} has been processed successfully.",
        "technical_summary": f"Status: {record.processing_status}, Category: {record.category}, Pages: {record.total_pages}",
        "bullet_points": [
            f"Processed chunks: {record.total_chunks}",
            f"Classification: {record.category}",
        ],
        "key_takeaways": ["The document was ingested and indexed for search."],
    }


@router.post("/compare")
async def compare_documents(doc_ids: list[str], db: Session = Depends(get_db)):
    records = db.query(DocumentRecord).filter(DocumentRecord.doc_id.in_(doc_ids)).all()
    return {
        "documents": [
            {
                "doc_id": record.doc_id,
                "file_name": record.file_name,
                "category": record.category,
                "status": record.processing_status,
            }
            for record in records
        ],
        "comparison": {
            "methodologies": "Compared through indexed metadata and categories.",
            "advantages": "Fast retrieval and structured metadata.",
            "disadvantages": "Basic implementation without external LLM integration.",
        },
    }
