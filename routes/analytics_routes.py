from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from src.database.base import SessionLocal
from src.database.models import DocumentRecord, QueryMetric

router = APIRouter(prefix="/analytics", tags=["Analytics"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/stats")
async def system_stats(db: Session = Depends(get_db)):
    docs = db.query(DocumentRecord).all()
    metrics = db.query(QueryMetric).all()
    category_counts = {}
    for doc in docs:
        category_counts[doc.category] = category_counts.get(doc.category, 0) + 1

    doc_counts = {}
    for metric in metrics:
        if metric.doc_id:
            doc_counts[metric.doc_id] = doc_counts.get(metric.doc_id, 0) + 1

    return {
        "total_documents": len(docs),
        "total_processed_chunks": sum(doc.total_chunks for doc in docs),
        "total_questions_answered": len(metrics),
        "category_distribution": category_counts,
        "top_queried_documents": sorted(doc_counts.items(), key=lambda item: item[1], reverse=True)[:5],
    }
