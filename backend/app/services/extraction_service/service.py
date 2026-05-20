import os
import io


class ExtractionService:
    """
    Extracts plain text from PDF, DOCX, and TXT files.
    """

    def extract(self, file_path: str) -> str:
        """Detect file type and delegate to correct extractor."""
        ext = os.path.splitext(file_path)[1].lower()

        if ext == ".pdf":
            return self._extract_pdf(file_path)
        elif ext == ".docx":
            return self._extract_docx(file_path)
        elif ext == ".txt":
            return self._extract_txt(file_path)
        else:
            raise ValueError(f"Unsupported file extension: {ext}")

    def _extract_pdf(self, file_path: str) -> str:
        """Extract text from PDF using pdfplumber (layout-aware)."""
        try:
            import pdfplumber
            text_parts = []
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
            return "\n\n".join(text_parts).strip()
        except Exception:
            # Fallback to PyPDF2
            import PyPDF2
            text_parts = []
            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
            return "\n\n".join(text_parts).strip()

    def _extract_docx(self, file_path: str) -> str:
        """Extract text from DOCX preserving paragraph structure."""
        from docx import Document
        doc = Document(file_path)
        paragraphs = []
        for para in doc.paragraphs:
            if para.text.strip():
                paragraphs.append(para.text.strip())
        # Also extract tables
        for table in doc.tables:
            for row in table.rows:
                row_texts = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_texts:
                    paragraphs.append(" | ".join(row_texts))
        return "\n\n".join(paragraphs)

    def _extract_txt(self, file_path: str) -> str:
        """Read plain text file with encoding fallback."""
        encodings = ["utf-8", "latin-1", "cp1252"]
        for enc in encodings:
            try:
                with open(file_path, "r", encoding=enc) as f:
                    return f.read().strip()
            except UnicodeDecodeError:
                continue
        raise ValueError(f"Could not decode text file: {file_path}")
