
import os
import re

from dotenv import load_dotenv
from google import genai

from chatbot.services.retrieval import RetrievalService


load_dotenv()


class GenerationService:

    def __init__(self):
        self.retrieval_service = RetrievalService()

        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in .env")

        self.client = genai.Client(api_key=api_key)
        self.model_name = "gemini-3.5-flash-lite"

    def retrieve_context(self, question, top_k=5, document_id=None):

        results = self.retrieval_service.retrieve(
            query=question,
            top_k=top_k,
            document_id=document_id
        )

        chunks = results["chunks"]

        context = "\n\n".join(
            [
                f"Document: {chunk.document.title}\n"
                f"Document ID: {chunk.document_id}\n"
                f"Page: {chunk.page_number}\n"
                f"Content: {chunk.text}"
                for chunk in chunks
            ]
        )

        return context, chunks

    def generate_answer(self, question, context):

        prompt = f"""
You are a document-based AI assistant.

Answer the user's question using only the
provided document context.

Rules:
Rules:
1. Answer using only the provided document context.
2. Do not use outside knowledge.
3. Every factual statement must have a citation.
4. Use this exact citation format:
   [Document: test2, Page: 5]
5. If information comes from multiple pages,
   write separate citations:
   [Document: test2, Page: 3] [Document: test2, Page: 5]
6. Never write multiple Page fields inside one citation.
7. Use the exact document title and page number from context.
8. Never invent document titles or page numbers.
9. If the answer is unavailable in the context,
   clearly say so.
10. If the requested information is not available
    in the provided context, clearly state that it
    is unavailable. Do not add citations to unrelated
    retrieved pages.
DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

ANSWER:
"""

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response")

        return response.text.strip()


    def validate_citations(self, answer, chunks):

        retrieved_sources = {
        (chunk.document.title, chunk.page_number)
        for chunk in chunks
        }

        citation_pattern = (
            r"\[Document:\s*(.*?)"
            r"(?=,\s*Page:)"
            r"((?:,\s*Page:\s*\d+)+)\]"
        )

        citations = re.findall(
            citation_pattern,
            answer,
            re.IGNORECASE
        )

        cited_sources = set()

        for title, page_section in citations:

            pages = re.findall(
                r"Page:\s*(\d+)",
                page_section,
                re.IGNORECASE
            )

        for page in pages:
            cited_sources.add(
                (title.strip(), int(page))
            )

        invalid_sources = cited_sources - retrieved_sources

        return {
            "valid": len(invalid_sources) == 0,

            "cited_sources": [
                {
                    "document": title,
                    "page_number": page
                }
                for title, page in sorted(cited_sources)
            ],

            "invalid_sources": [
                {
                    "document": title,
                    "page_number": page
                }
                for title, page in sorted(invalid_sources)
            ]
        }

    def ask_question(self, question, top_k=5, document_id=None):

        context, chunks = self.retrieve_context(
            question,
            top_k=top_k,
            document_id=document_id
        )

        if not chunks:
            return {
                "question": question,
                "answer": "No relevant information found.",
                "sources": [],
                "citation_validation": None,
                "error": None
            }

        sources = [
            {
                "document_id": chunk.document_id,
                "document_title": chunk.document.title,
                "page_number": chunk.page_number,
                "chunk_id": chunk.id
            }
            for chunk in chunks
        ]

        try:
            answer = self.generate_answer(question, context)

        except Exception as exc:
            from google.genai import errors

            if isinstance(exc, errors.ServerError) and exc.code == 503:
                return {
                    "question": question,
                    "answer": "Gemini is temporarily busy. Please try again later.",
                    "sources": sources,
                    "citation_validation": None,
                    "error": "GEMINI_SERVICE_UNAVAILABLE"
                }

            raise

        citation_validation = self.validate_citations(
            answer,
            chunks
        )

        return {
            "question": question,
            "answer": answer,
            "sources": sources,
            "citation_validation": citation_validation,
            "error": None
        }
