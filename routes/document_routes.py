import os
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from src.database.base import Base, SessionLocal, engine
from src.database.models import DocumentRecord
from src.document_processing.pdf_parser import DocumentProcessor
from src.ml.dataset_prep import sample_training_data
from src.ml.predictor import TextClassifier
from src.vector_store.manager import VectorStoreManager

router = APIRouter(prefix="/documents", tags=["Document Management"])
UPLOAD_DIR = "./data/raw_documents"
os.makedirs(UPLOAD_DIR, exist_ok=True)

Base.metadata.create_all(bind=engine)

processor = DocumentProcessor()
vector_store = VectorStoreManager(persist_dir="./data/vector_db")
classifier = TextClassifier(model_path="./models/tf_classifier.pkl")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    doc_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{doc_id}_{file.filename}")
    with open(file_path, "wb") as handle:
        handle.write(await file.read())

    record = DocumentRecord(
        doc_id=doc_id,
        file_name=file.filename,
        processing_status="PROCESSING",
        file_path=file_path,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    pages_data = processor.extract_text_with_metadata(file_path, doc_id)
    chunks = processor.create_chunks(pages_data)
    total_chunks = vector_store.index_documents(chunks)

    if not classifier.is_trained:
        train_texts, train_labels = sample_training_data()
        classifier.train(train_texts, train_labels)

    category = classifier.predict("\n".join(chunk["text"] for chunk in chunks[:3]))

    record.total_pages = len(pages_data)
    record.total_chunks = total_chunks
    record.processing_status = "PROCESSED"
    record.category = category
    db.commit()

    return {
        "message": "Document uploaded successfully and processed.",
        "metadata": {
            "doc_id": doc_id,
            "file_name": file.filename,
            "status": "PROCESSED",
            "category": category,
            "total_pages": len(pages_data),
            "total_chunks": total_chunks,
        },
    }


@router.get("/")
async def list_documents(db: Session = Depends(get_db)):
    docs = db.query(DocumentRecord).all()
    return [{
        "doc_id": doc.doc_id,
        "file_name": doc.file_name,
        "status": doc.processing_status,
        "category": doc.category,
        "total_pages": doc.total_pages,
        "total_chunks": doc.total_chunks,
    } for doc in docs]


@router.delete("/{doc_id}")
async def delete_document(doc_id: str, db: Session = Depends(get_db)):
    record = db.query(DocumentRecord).filter(DocumentRecord.doc_id == doc_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Document not found")
    if record.file_path and os.path.exists(record.file_path):
        os.remove(record.file_path)
    db.delete(record)
    db.commit()
    return {"message": "Document deleted", "doc_id": doc_id}


@router.post("/{doc_id}/reprocess")
async def reprocess_document(doc_id: str, db: Session = Depends(get_db)):
    record = db.query(DocumentRecord).filter(DocumentRecord.doc_id == doc_id).first()
    if not record or not record.file_path or not os.path.exists(record.file_path):
        raise HTTPException(status_code=404, detail="Document not found")

    record.processing_status = "PROCESSING"
    db.commit()

    pages_data = processor.extract_text_with_metadata(record.file_path, doc_id)
    chunks = processor.create_chunks(pages_data)
    total_chunks = vector_store.index_documents(chunks)

    if not classifier.is_trained:
        train_texts, train_labels = sample_training_data()
        classifier.train(train_texts, train_labels)

    category = classifier.predict("\n".join(chunk["text"] for chunk in chunks[:3]))

    record.total_pages = len(pages_data)
    record.total_chunks = total_chunks
    record.processing_status = "PROCESSED"
    record.category = category
    db.commit()

    return {"message": "Document reprocessed", "doc_id": doc_id, "category": category}
