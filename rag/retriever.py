"""
ChromaDB retriever wrapper for the PDF Agent.

Provides a LangChain-compatible retriever and a standalone search tool
that can be registered with agents.
"""

from typing import Optional

from langchain_core.tools import tool
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

from config.settings import get_settings


class DocumentRetriever:
    """Wraps ChromaDB as a LangChain retriever with optional metadata filtering."""

    COLLECTION_NAME = "alphavest_documents"

    def __init__(self, settings=None):
        self.settings = settings or get_settings()

        if "sentence-transformers" in self.settings.embedding_model or not self.settings.openai_api_key:
            from langchain_community.embeddings import HuggingFaceEmbeddings
            model_name = self.settings.embedding_model
            if "text-embedding" in model_name:
                model_name = "sentence-transformers/all-MiniLM-L6-v2"
            self._embeddings = HuggingFaceEmbeddings(model_name=model_name)
        else:
            from langchain_openai import OpenAIEmbeddings
            self._embeddings = OpenAIEmbeddings(
                model=self.settings.embedding_model,
                openai_api_key=self.settings.openai_api_key,
            )

        self._vectorstore = Chroma(
            collection_name=self.COLLECTION_NAME,
            embedding_function=self._embeddings,
            persist_directory=self.settings.chroma_persist_dir,
        )

    def as_retriever(self, k: Optional[int] = None, **kwargs):
        """
        Return a LangChain Retriever from the ChromaDB store.

        Args:
            k: Number of documents to retrieve (defaults to settings.retriever_k).
        """
        search_k = k or self.settings.retriever_k
        return self._vectorstore.as_retriever(
            search_type="similarity",
            search_kwargs={"k": search_k, **kwargs},
        )

    def search(
        self,
        query: str,
        k: Optional[int] = None,
        filter_doc_type: Optional[str] = None,
        filter_company: Optional[str] = None,
    ) -> list[Document]:
        """
        Perform a similarity search with optional metadata filters.

        Args:
            query: The search query.
            k: Number of results.
            filter_doc_type: Filter by document type.
            filter_company: Filter by company name.

        Returns:
            List of LangChain Document objects.
        """
        search_k = k or self.settings.retriever_k
        where_filter = {}

        if filter_doc_type:
            where_filter["doc_type"] = filter_doc_type
        if filter_company:
            where_filter["company_name"] = filter_company

        search_kwargs = {"k": search_k}
        if where_filter:
            search_kwargs["filter"] = where_filter

        return self._vectorstore.similarity_search(query, **search_kwargs)

    def format_results(self, docs: list[Document]) -> str:
        """Format retrieved documents into a readable string."""
        if not docs:
            return "No relevant document chunks found."

        parts = []
        for i, doc in enumerate(docs, 1):
            source = doc.metadata.get("source", "Unknown")
            page = doc.metadata.get("page", "?")
            doc_type = doc.metadata.get("doc_type", "document")
            parts.append(
                f"**Chunk {i}** (Source: {source}, Page: {page}, Type: {doc_type})\n"
                f"{doc.page_content}\n"
            )
        return "\n---\n".join(parts)


# ── Standalone tool for agent registration ──────────────────────────────

_retriever_instance: Optional[DocumentRetriever] = None


def _get_retriever() -> DocumentRetriever:
    """Lazy singleton for the retriever."""
    global _retriever_instance
    if _retriever_instance is None:
        _retriever_instance = DocumentRetriever()
    return _retriever_instance


@tool
def search_uploaded_documents(query: str) -> str:
    """
    Search through uploaded annual reports, quarterly reports, and financial
    documents to find relevant information.

    Use this tool when the user asks questions about their uploaded documents
    or wants to find specific data from reports.

    Args:
        query: The search query, e.g. 'What was Apple revenue in 2024?'

    Returns:
        Relevant text chunks from the uploaded documents with source references.
    """
    try:
        retriever = _get_retriever()
        docs = retriever.search(query)
        return retriever.format_results(docs)
    except Exception as e:
        return f"Error searching documents: {str(e)}"


# Export
retriever_tools = [search_uploaded_documents]
