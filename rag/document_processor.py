"""
Document processing pipeline: PDF → chunks → embeddings → ChromaDB.

Handles ingestion of annual reports, quarterly reports, investor presentations,
and financial statements into the vector store.
"""

from pathlib import Path
from typing import Optional

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

from config.settings import get_settings


class DocumentProcessor:
    """Ingests PDF documents into ChromaDB for RAG retrieval."""

    COLLECTION_NAME = "alphavest_documents"

    def __init__(self, settings=None):
        self.settings = settings or get_settings()
        self.settings.ensure_directories()

        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.settings.chunk_size,
            chunk_overlap=self.settings.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len,
        )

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

    @property
    def vectorstore(self) -> Chroma:
        """Access the underlying Chroma vector store."""
        return self._vectorstore

    def ingest_pdf(
        self,
        file_path: str,
        doc_type: str = "annual_report",
        company_name: Optional[str] = None,
    ) -> dict:
        """
        Load a PDF, split into chunks, embed, and store in ChromaDB.

        Args:
            file_path: Path to the PDF file.
            doc_type: One of 'annual_report', 'quarterly_report',
                      'investor_presentation', 'financial_statement'.
            company_name: Optional company name to tag the chunks with.

        Returns:
            dict with 'status', 'filename', 'num_chunks', 'doc_type'.
        """
        path = Path(file_path)

        if not path.exists():
            return {"status": "error", "message": f"File not found: {file_path}"}

        if path.suffix.lower() != ".pdf":
            return {"status": "error", "message": f"Not a PDF: {path.name}"}

        # Load pages
        loader = PyPDFLoader(str(path))
        pages = loader.load()

        if not pages:
            return {
                "status": "warning",
                "message": f"No text extracted from {path.name}",
                "num_chunks": 0,
            }

        # Add metadata to each page
        for page in pages:
            page.metadata.update(
                {
                    "source": path.name,
                    "doc_type": doc_type,
                    "company_name": company_name or "unknown",
                }
            )

        # Split into chunks
        chunks = self._splitter.split_documents(pages)

        # Store in ChromaDB
        self._vectorstore.add_documents(chunks)

        return {
            "status": "success",
            "filename": path.name,
            "num_pages": len(pages),
            "num_chunks": len(chunks),
            "doc_type": doc_type,
            "company_name": company_name or "unknown",
        }

    def ingest_multiple(
        self,
        file_paths: list[str],
        doc_type: str = "annual_report",
        company_name: Optional[str] = None,
    ) -> list[dict]:
        """Ingest multiple PDFs sequentially."""
        results = []
        for fp in file_paths:
            result = self.ingest_pdf(fp, doc_type=doc_type, company_name=company_name)
            results.append(result)
        return results

    def get_document_count(self) -> int:
        """Return the total number of chunks in the vector store."""
        try:
            collection = self._vectorstore._collection
            return collection.count()
        except Exception:
            return 0

    def list_sources(self) -> list[str]:
        """Return a list of unique source filenames in the store."""
        try:
            collection = self._vectorstore._collection
            result = collection.get(include=["metadatas"])
            sources = set()
            for meta in result.get("metadatas", []):
                if meta and "source" in meta:
                    sources.add(meta["source"])
            return sorted(sources)
        except Exception:
            return []

    def clear(self) -> None:
        """Delete all documents from the vector store."""
        try:
            collection = self._vectorstore._collection
            ids = collection.get()["ids"]
            if ids:
                collection.delete(ids=ids)
        except Exception:
            pass
