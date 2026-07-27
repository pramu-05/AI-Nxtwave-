from typing import List, Dict, Any


class RAGQuestionAnswering:
    def __init__(self, vector_store):
        self.vector_store = vector_store

    def answer_question(self, query: str, session_history: str = "") -> Dict[str, Any]:
        docs = self.vector_store.search(query, top_k=4)
        context_parts: List[str] = []
        citations: List[Dict[str, Any]] = []
        for doc in docs:
            metadata = doc["metadata"]
            context_parts.append(
                f"Source: {metadata.get('doc_id', 'Unknown')} | Page {metadata.get('page_number', 'N/A')}\n{doc['text']}"
            )
            citations.append({
                "document": metadata.get("doc_id", "Unknown"),
                "page": metadata.get("page_number", "N/A"),
            })

        if not context_parts:
            answer = "I cannot determine the answer from the provided documents."
        else:
            context = "\n\n---\n\n".join(context_parts)
            answer = (
                f"Based on the retrieved context, here is the answer.\n\nContext:\n{context}\n\n"
                f"Conversation History: {session_history or 'None'}"
            )

        return {
            "answer": answer,
            "citations": citations,
            "retrieved_context": [doc["text"] for doc in docs],
        }
