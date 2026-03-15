"""Resume extraction service for uploaded files."""

from io import BytesIO


class ResumeExtractionError(Exception):
    """Raised when resume extraction fails."""

    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code
        self.message = message


class ResumeExtractionService:
    """Extracts model-readable text from uploaded resume files."""

    def extract_text(self, content: bytes, extension: str) -> str:
        """Extract text from PDF or DOCX with fallback behavior."""
        if not content:
            raise ResumeExtractionError("resume_file_empty", "Uploaded resume file is empty.")

        if extension == ".pdf":
            text = self._extract_pdf_with_primary(content)
            if text:
                return text
            fallback_text = self._extract_pdf_with_fallback(content)
            if fallback_text:
                return fallback_text
            raise ResumeExtractionError(
                "resume_extraction_empty_text",
                "Resume extraction produced empty text. Please upload a text-based PDF or DOCX.",
            )

        if extension == ".docx":
            text = self._extract_docx(content)
            if text:
                return text
            raise ResumeExtractionError(
                "resume_extraction_empty_text",
                "Resume extraction produced empty text. Please verify the DOCX content.",
            )

        raise ResumeExtractionError("unsupported_resume_type", "Resume file must be PDF or DOCX.")

    def _extract_pdf_with_primary(self, content: bytes) -> str:
        """Primary PDF extraction using pypdf."""
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise ResumeExtractionError(
                "resume_extraction_dependency_missing",
                "PDF extraction dependency is missing (pypdf).",
            ) from exc

        try:
            reader = PdfReader(BytesIO(content))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
            return self._normalize_text(text)
        except Exception:
            return ""

    def _extract_pdf_with_fallback(self, content: bytes) -> str:
        """Fallback PDF extraction using pdfplumber."""
        try:
            import pdfplumber
        except ImportError as exc:
            raise ResumeExtractionError(
                "resume_extraction_dependency_missing",
                "PDF fallback extraction dependency is missing (pdfplumber).",
            ) from exc

        try:
            with pdfplumber.open(BytesIO(content)) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
            return self._normalize_text(text)
        except Exception:
            return ""

    def _extract_docx(self, content: bytes) -> str:
        """DOCX extraction using python-docx."""
        try:
            from docx import Document
        except ImportError as exc:
            raise ResumeExtractionError(
                "resume_extraction_dependency_missing",
                "DOCX extraction dependency is missing (python-docx).",
            ) from exc

        try:
            document = Document(BytesIO(content))
            text = "\n".join(paragraph.text for paragraph in document.paragraphs)
            return self._normalize_text(text)
        except Exception as exc:
            raise ResumeExtractionError(
                "resume_extraction_failed",
                "Failed to parse DOCX resume file.",
            ) from exc

    @staticmethod
    def _normalize_text(raw_text: str) -> str:
        lines = [line.strip() for line in raw_text.splitlines()]
        compact = [line for line in lines if line]
        return "\n".join(compact).strip()


resume_extraction_service = ResumeExtractionService()
