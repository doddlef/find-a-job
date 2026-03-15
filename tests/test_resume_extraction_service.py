"""Resume extraction service tests."""

from app.domain.services.resume_extraction_service import ResumeExtractionError, ResumeExtractionService


def test_pdf_primary_extraction_success(monkeypatch) -> None:
    service = ResumeExtractionService()
    monkeypatch.setattr(service, "_extract_pdf_with_primary", lambda content: "Primary text")
    monkeypatch.setattr(service, "_extract_pdf_with_fallback", lambda content: "Fallback text")

    result = service.extract_text(b"%PDF-1.4", ".pdf")

    assert result == "Primary text"


def test_pdf_fallback_used_when_primary_empty(monkeypatch) -> None:
    service = ResumeExtractionService()
    monkeypatch.setattr(service, "_extract_pdf_with_primary", lambda content: "")
    monkeypatch.setattr(service, "_extract_pdf_with_fallback", lambda content: "Fallback text")

    result = service.extract_text(b"%PDF-1.4", ".pdf")

    assert result == "Fallback text"


def test_pdf_raises_when_primary_and_fallback_empty(monkeypatch) -> None:
    service = ResumeExtractionService()
    monkeypatch.setattr(service, "_extract_pdf_with_primary", lambda content: "")
    monkeypatch.setattr(service, "_extract_pdf_with_fallback", lambda content: "")

    try:
        service.extract_text(b"%PDF-1.4", ".pdf")
        assert False, "Expected ResumeExtractionError"
    except ResumeExtractionError as exc:
        assert exc.code == "resume_extraction_empty_text"


def test_docx_extraction_success(monkeypatch) -> None:
    service = ResumeExtractionService()
    monkeypatch.setattr(service, "_extract_docx", lambda content: "DOCX text")

    result = service.extract_text(b"PK\x03\x04", ".docx")

    assert result == "DOCX text"


def test_empty_file_raises_error() -> None:
    service = ResumeExtractionService()

    try:
        service.extract_text(b"", ".pdf")
        assert False, "Expected ResumeExtractionError"
    except ResumeExtractionError as exc:
        assert exc.code == "resume_file_empty"


def test_docx_parse_failure_raises_error(monkeypatch) -> None:
    service = ResumeExtractionService()

    def _raise(_: bytes) -> str:
        raise ResumeExtractionError("resume_extraction_failed", "Failed to parse DOCX resume file.")

    monkeypatch.setattr(service, "_extract_docx", _raise)

    try:
        service.extract_text(b"PK\x03\x04", ".docx")
        assert False, "Expected ResumeExtractionError"
    except ResumeExtractionError as exc:
        assert exc.code == "resume_extraction_failed"
