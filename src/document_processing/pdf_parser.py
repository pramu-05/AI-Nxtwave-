from typing import Any, Dict, List
from pypdf import PdfReader


class DocumentProcessor:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 150):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def extract_text_with_metadata(self, pdf_path: str, doc_id: str) -> List[Dict[str, Any]]:
        fallback_text = self._fallback_text_from_file(pdf_path)
        try:
            reader = PdfReader(pdf_path)
            extracted_pages: List[Dict[str, Any]] = []
            for page_num, page in enumerate(reader.pages, start=1):
                try:
                    text = page.extract_text() or ""
                except Exception:
                    text = ""
                if text.strip():
                    extracted_pages.append({
                        "doc_id": doc_id,
                        "page_number": page_num,
                        "text": text.strip(),
                    })
            if extracted_pages:
                return extracted_pages
        except Exception:
            pass

        return [{"doc_id": doc_id, "page_number": 1, "text": fallback_text}]

    def _fallback_text_from_file(self, pdf_path: str) -> str:
        try:
            with open(pdf_path, "rb") as handle:
                raw_bytes = handle.read()
        except Exception:
            return "No readable text found in uploaded document."

        text = raw_bytes.decode("utf-8", errors="ignore")
        if not text.strip():
            return "No readable text found in uploaded document."
        return "\n".join(line.strip() for line in text.splitlines() if line.strip())

    def create_chunks(self, pages_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        chunks: List[Dict[str, Any]] = []
        chunk_id = 0
        for page in pages_data:
            text = page["text"]
            start = 0
            while start < len(text):
                end = start + self.chunk_size
                chunk_text = text[start:end]
                chunks.append({
                    "chunk_id": f"{page['doc_id']}_c{chunk_id}",
                    "doc_id": page["doc_id"],
                    "page_number": page["page_number"],
                    "text": chunk_text,
                })
                chunk_id += 1
                start += self.chunk_size - self.chunk_overlap
        return chunks
