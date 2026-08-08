"""
PDF parsing tool for extracting text from uploaded documents.
Uses PyPDFLoader from langchain_community.
"""

from pathlib import Path

from langchain_core.tools import tool


@tool
def parse_pdf(file_path: str) -> str:
    """
    Extract text content from a PDF file.

    Use this tool when you need to read the raw text from an uploaded
    annual report, quarterly report, investor presentation, or financial statement.

    Args:
        file_path: Absolute or relative path to the PDF file.

    Returns:
        Extracted text from all pages, with page numbers annotated.
    """
    path = Path(file_path)

    if not path.exists():
        return f"Error: File not found at '{file_path}'."

    if path.suffix.lower() != ".pdf":
        return f"Error: File '{path.name}' is not a PDF."

    try:
        from langchain_community.document_loaders import PyPDFLoader

        loader = PyPDFLoader(str(path))
        pages = loader.load()

        if not pages:
            return f"Warning: No text could be extracted from '{path.name}'."

        output_parts = []
        for page in pages:
            page_num = page.metadata.get("page", "?")
            text = page.page_content.strip()
            if text:
                output_parts.append(f"--- Page {page_num} ---\n{text}")

        if not output_parts:
            return f"Warning: PDF '{path.name}' appears to contain no readable text (may be scanned/image-based)."

        return (
            f"**Extracted from: {path.name}** ({len(pages)} pages)\n\n"
            + "\n\n".join(output_parts)
        )

    except Exception as e:
        return f"Error parsing PDF '{path.name}': {str(e)}"


# Export list for agent tool registration
pdf_tools = [parse_pdf]
