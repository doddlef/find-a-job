"""Application workspace lifecycle endpoints."""

from pathlib import Path
import hashlib
import json

from fastapi import APIRouter, status
from fastapi import File, UploadFile
from fastapi import Header
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.api.v1.schemas.application import (
    ApplicationCreateRequest,
    ApplicationWorkspaceDataResponse,
    ApplicationWorkspaceResponse,
    ArtifactDataResponse,
    ArtifactResponse,
    CompanyIntelDataResponse,
    CompanyIntelResponse,
    CompanyIntelResultResponse,
    JobDescriptionAnalysisDataResponse,
    JobDescriptionAnalysisResultResponse,
    JobDescriptionAnalysisResponse,
    JobDescriptionAnalyzeRequest,
    InterviewPrepDataResponse,
    InterviewPrepPackageResponse,
    InterviewPrepResultResponse,
    ResumeExportPdfDataResponse,
    ResumeExportPdfResponse,
    ResumePolishResultDataResponse,
    ResumePolishResultResponse,
    ResumeSelectRequest,
    WorkflowStateDataResponse,
    WorkflowStateResponse,
)
from app.api.v1.schemas.common import ErrorObject, ErrorResponse
from app.domain.services.application_workspace_service import (
    IdempotencyStatus,
    application_workspace_service,
)
from app.domain.services.communication_service import communication_service
from app.domain.services.company_intel_service import company_intel_service
from app.domain.services.interview_prep_service import interview_prep_service
from app.domain.services.job_description_service import job_description_service
from app.domain.services.resume_extraction_service import (
    ResumeExtractionError,
    resume_extraction_service,
)
from app.domain.services.resume_polish_service import resume_polish_service
from app.domain.models.enums import ArtifactType

router = APIRouter(prefix="/applications", tags=["applications"])

ALLOWED_RESUME_EXTENSIONS = {".pdf", ".docx"}
ALLOWED_RESUME_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
OPTIONAL_RESUME_MIME_TYPES = {"", "application/octet-stream"}


@router.post("", response_model=ApplicationWorkspaceDataResponse, status_code=status.HTTP_201_CREATED)
async def create_application_workspace(
    payload: ApplicationCreateRequest,
) -> ApplicationWorkspaceDataResponse:
    """Create a new application workspace."""
    workspace = application_workspace_service.create_workspace(
        target_role=payload.target_role,
        company_name=payload.company_name,
    )
    return ApplicationWorkspaceDataResponse(
        data=ApplicationWorkspaceResponse.model_validate(
            workspace.model_dump(exclude={"idempotency_records"})
        )
    )


@router.get("/{application_id}", response_model=ApplicationWorkspaceDataResponse)
async def get_application_workspace(
    application_id: str,
) -> ApplicationWorkspaceDataResponse | JSONResponse:
    """Read one application workspace."""
    workspace = application_workspace_service.get_workspace(application_id)
    if workspace is None:
        return _not_found_response(application_id)

    return ApplicationWorkspaceDataResponse(
        data=ApplicationWorkspaceResponse.model_validate(
            workspace.model_dump(exclude={"idempotency_records"})
        )
    )


@router.post("/{application_id}/resume/select", response_model=ApplicationWorkspaceDataResponse)
async def select_application_resume(
    application_id: str,
    payload: ResumeSelectRequest,
) -> ApplicationWorkspaceDataResponse | JSONResponse:
    """Select uploaded or pre-stored resume source for an application workspace."""
    workspace = application_workspace_service.select_resume_source(
        application_id=application_id,
        source=payload.source,
        resume_id=payload.resume_id,
        raw_text=payload.raw_text,
        file_name=payload.file_name,
    )
    if workspace is None:
        return _not_found_response(application_id)

    return ApplicationWorkspaceDataResponse(
        data=ApplicationWorkspaceResponse.model_validate(
            workspace.model_dump(exclude={"idempotency_records"})
        )
    )


@router.post("/{application_id}/resume/upload", response_model=ApplicationWorkspaceDataResponse)
async def upload_application_resume(
    application_id: str,
    file: UploadFile = File(...),
) -> ApplicationWorkspaceDataResponse | JSONResponse:
    """Upload one resume file (PDF/DOCX) and persist metadata under workspace."""
    if not file.filename:
        return _bad_request_response("resume_file_missing", application_id)

    extension = Path(file.filename).suffix.lower()
    if extension not in ALLOWED_RESUME_EXTENSIONS:
        return _bad_request_response("unsupported_resume_type", application_id)

    content_type = (file.content_type or "").strip().lower()
    if content_type not in ALLOWED_RESUME_MIME_TYPES | OPTIONAL_RESUME_MIME_TYPES:
        return _bad_request_response("unsupported_resume_type", application_id)

    content = await file.read()
    file_size_bytes = len(content)
    if file_size_bytes > settings.resume_upload_max_bytes:
        return _bad_request_response("resume_file_too_large", application_id)

    try:
        extracted_text = resume_extraction_service.extract_text(content, extension=extension)
    except ResumeExtractionError as exc:
        return _bad_request_response(exc.code, application_id, message_override=exc.message)

    workspace = application_workspace_service.upload_resume_file_metadata(
        application_id=application_id,
        file_name=file.filename,
        mime_type=(
            content_type
            if content_type in ALLOWED_RESUME_MIME_TYPES
            else _mime_type_from_extension(extension)
        ),
        file_size_bytes=file_size_bytes,
        raw_text=extracted_text,
    )
    if workspace is None:
        return _not_found_response(application_id)

    return ApplicationWorkspaceDataResponse(
        data=ApplicationWorkspaceResponse.model_validate(
            workspace.model_dump(exclude={"idempotency_records"})
        )
    )


@router.post(
    "/{application_id}/job-descriptions/analyze",
    response_model=JobDescriptionAnalysisDataResponse,
)
async def analyze_job_description(
    application_id: str,
    payload: JobDescriptionAnalyzeRequest,
) -> JobDescriptionAnalysisDataResponse | JSONResponse:
    """Analyze pasted job description and persist result for the workspace."""
    analysis = job_description_service.analyze(payload.jd_text)
    workspace = application_workspace_service.save_job_description_analysis(
        application_id=application_id,
        analysis=analysis,
    )
    if workspace is None:
        return _not_found_response(application_id)

    return JobDescriptionAnalysisDataResponse(
        data=JobDescriptionAnalysisResultResponse(
            application_id=application_id,
            analysis=JobDescriptionAnalysisResponse.model_validate(analysis.model_dump()),
        )
    )


@router.post(
    "/{application_id}/resumes/polish",
    response_model=ResumePolishResultDataResponse,
)
async def polish_resume(
    application_id: str,
) -> ResumePolishResultDataResponse | JSONResponse:
    """Generate profile gaps and resume improvement points."""
    can_polish, error_code = application_workspace_service.can_polish_resume(application_id)
    if not can_polish:
        if error_code == "workspace_not_found":
            return _not_found_response(application_id)
        return _bad_request_response(error_code or "invalid_request", application_id)

    workspace = application_workspace_service.get_workspace(application_id)
    if workspace is None or workspace.resume is None or workspace.job_description_analysis is None:
        return _bad_request_response("invalid_workspace_state", application_id)

    resume_text = workspace.resume.raw_text or ""
    polish_result = resume_polish_service.polish(
        resume_text=resume_text,
        jd_analysis=workspace.job_description_analysis,
    )
    saved = application_workspace_service.save_resume_polish_result(
        application_id=application_id,
        polish_result=polish_result,
    )
    if saved is None:
        return _not_found_response(application_id)

    return ResumePolishResultDataResponse(
        data=ResumePolishResultResponse.model_validate(polish_result.model_dump())
    )


@router.post(
    "/{application_id}/resumes/export-pdf",
    response_model=ResumeExportPdfDataResponse,
)
async def export_polished_resume_pdf(
    application_id: str,
) -> ResumeExportPdfDataResponse | JSONResponse:
    """Export polished resume output as PDF-like base64 payload."""
    can_export, error_code = application_workspace_service.can_export_polished_resume(
        application_id
    )
    if not can_export:
        if error_code == "workspace_not_found":
            return _not_found_response(application_id)
        return _bad_request_response(error_code or "invalid_request", application_id)

    workspace = application_workspace_service.get_workspace(application_id)
    if workspace is None or workspace.resume_polish_result is None:
        return _bad_request_response("resume_polish_required", application_id)

    content_base64 = resume_polish_service.render_pdf_base64(
        application_id=application_id,
        polish_result=workspace.resume_polish_result,
    )
    payload = ResumeExportPdfResponse(
        application_id=application_id,
        file_name=f"{application_id}_resume_polished.pdf",
        mime_type="application/pdf",
        content_base64=content_base64,
    )
    return ResumeExportPdfDataResponse(data=payload)


@router.post(
    "/{application_id}/company-intel/fetch",
    response_model=CompanyIntelDataResponse,
)
async def fetch_company_intel(
    application_id: str,
) -> CompanyIntelDataResponse | JSONResponse:
    """Gather company signals for one application workspace."""
    workspace = application_workspace_service.get_workspace(application_id)
    if workspace is None:
        return _not_found_response(application_id)

    company_intel = company_intel_service.fetch(
        company_name=workspace.company_name,
        target_role=workspace.target_role,
        jd_analysis=workspace.job_description_analysis,
    )
    saved = application_workspace_service.save_company_intel(
        application_id=application_id,
        company_intel=company_intel,
    )
    if saved is None:
        return _not_found_response(application_id)

    return CompanyIntelDataResponse(
        data=CompanyIntelResultResponse(
            application_id=application_id,
            intel=CompanyIntelResponse.model_validate(company_intel.model_dump()),
        )
    )


@router.post(
    "/{application_id}/artifacts/cover-letter/generate",
    response_model=ArtifactDataResponse,
)
async def generate_cover_letter(
    application_id: str,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> ArtifactDataResponse | JSONResponse:
    """Generate one cover letter draft when explicitly requested by user."""
    workspace = application_workspace_service.get_workspace(application_id)
    if workspace is None:
        return _not_found_response(application_id)

    endpoint_name = "artifacts.cover_letter.generate"
    payload_hash = _idempotency_payload_hash(
        endpoint_name,
        {
            "company_name": workspace.company_name,
            "target_role": workspace.target_role,
            "resume_text": workspace.resume.raw_text if workspace.resume else None,
            "jd_analysis": (
                workspace.job_description_analysis.model_dump(mode="json")
                if workspace.job_description_analysis
                else None
            ),
        },
    )
    if idempotency_key:
        status_result, replay_artifact = application_workspace_service.get_idempotent_artifact(
            application_id=application_id,
            endpoint=endpoint_name,
            key=idempotency_key,
            payload_hash=payload_hash,
        )
        if status_result == IdempotencyStatus.CONFLICT:
            return _conflict_response(
                code="idempotency_key_conflict",
                message="Idempotency key already used with different payload.",
                details={
                    "application_id": application_id,
                    "endpoint": endpoint_name,
                    "idempotency_key": idempotency_key,
                },
            )
        if status_result == IdempotencyStatus.REPLAY and replay_artifact is not None:
            return ArtifactDataResponse(
                data=ArtifactResponse.model_validate(replay_artifact.model_dump())
            )

    content, generation_metadata = communication_service.generate_cover_letter_with_trace(
        company_name=workspace.company_name,
        target_role=workspace.target_role,
        resume_text=(workspace.resume.raw_text if workspace.resume else None),
        jd_analysis=workspace.job_description_analysis,
    )
    artifact = application_workspace_service.save_generated_artifact(
        application_id=application_id,
        artifact_type=ArtifactType.COVER_LETTER,
        content=content,
        generation_metadata=generation_metadata,
    )
    if artifact is None:
        return _not_found_response(application_id)
    if idempotency_key:
        application_workspace_service.save_idempotency_record(
            application_id=application_id,
            endpoint=endpoint_name,
            key=idempotency_key,
            payload_hash=payload_hash,
            artifact_id=artifact.artifact_id,
        )
    return ArtifactDataResponse(data=ArtifactResponse.model_validate(artifact.model_dump()))


@router.post(
    "/{application_id}/artifacts/cold-message/generate",
    response_model=ArtifactDataResponse,
)
async def generate_cold_message(
    application_id: str,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> ArtifactDataResponse | JSONResponse:
    """Generate one cold message draft when explicitly requested by user."""
    workspace = application_workspace_service.get_workspace(application_id)
    if workspace is None:
        return _not_found_response(application_id)

    endpoint_name = "artifacts.cold_message.generate"
    payload_hash = _idempotency_payload_hash(
        endpoint_name,
        {
            "company_name": workspace.company_name,
            "target_role": workspace.target_role,
            "resume_text": workspace.resume.raw_text if workspace.resume else None,
            "jd_analysis": (
                workspace.job_description_analysis.model_dump(mode="json")
                if workspace.job_description_analysis
                else None
            ),
        },
    )
    if idempotency_key:
        status_result, replay_artifact = application_workspace_service.get_idempotent_artifact(
            application_id=application_id,
            endpoint=endpoint_name,
            key=idempotency_key,
            payload_hash=payload_hash,
        )
        if status_result == IdempotencyStatus.CONFLICT:
            return _conflict_response(
                code="idempotency_key_conflict",
                message="Idempotency key already used with different payload.",
                details={
                    "application_id": application_id,
                    "endpoint": endpoint_name,
                    "idempotency_key": idempotency_key,
                },
            )
        if status_result == IdempotencyStatus.REPLAY and replay_artifact is not None:
            return ArtifactDataResponse(
                data=ArtifactResponse.model_validate(replay_artifact.model_dump())
            )

    content, generation_metadata = communication_service.generate_cold_message_with_trace(
        company_name=workspace.company_name,
        target_role=workspace.target_role,
        resume_text=(workspace.resume.raw_text if workspace.resume else None),
        jd_analysis=workspace.job_description_analysis,
    )
    artifact = application_workspace_service.save_generated_artifact(
        application_id=application_id,
        artifact_type=ArtifactType.COLD_MESSAGE,
        content=content,
        generation_metadata=generation_metadata,
    )
    if artifact is None:
        return _not_found_response(application_id)
    if idempotency_key:
        application_workspace_service.save_idempotency_record(
            application_id=application_id,
            endpoint=endpoint_name,
            key=idempotency_key,
            payload_hash=payload_hash,
            artifact_id=artifact.artifact_id,
        )
    return ArtifactDataResponse(data=ArtifactResponse.model_validate(artifact.model_dump()))


@router.post(
    "/{application_id}/interview-prep/generate",
    response_model=InterviewPrepDataResponse,
)
async def generate_interview_prep(
    application_id: str,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> InterviewPrepDataResponse | JSONResponse:
    """Generate interview prep package on explicit user request."""
    workspace = application_workspace_service.get_workspace(application_id)
    if workspace is None:
        return _not_found_response(application_id)

    endpoint_name = "interview_prep.generate"
    payload_hash = _idempotency_payload_hash(
        endpoint_name,
        {
            "company_name": workspace.company_name,
            "target_role": workspace.target_role,
            "resume_text": workspace.resume.raw_text if workspace.resume else None,
            "jd_analysis": (
                workspace.job_description_analysis.model_dump(mode="json")
                if workspace.job_description_analysis
                else None
            ),
        },
    )
    if idempotency_key:
        status_result, replay_artifact = application_workspace_service.get_idempotent_artifact(
            application_id=application_id,
            endpoint=endpoint_name,
            key=idempotency_key,
            payload_hash=payload_hash,
        )
        if status_result == IdempotencyStatus.CONFLICT:
            return _conflict_response(
                code="idempotency_key_conflict",
                message="Idempotency key already used with different payload.",
                details={
                    "application_id": application_id,
                    "endpoint": endpoint_name,
                    "idempotency_key": idempotency_key,
                },
            )
        if status_result == IdempotencyStatus.REPLAY and replay_artifact is not None:
            package_payload = InterviewPrepPackageResponse.model_validate_json(replay_artifact.content)
            return InterviewPrepDataResponse(
                data=InterviewPrepResultResponse(
                    application_id=application_id,
                    interview_prep=package_payload,
                    artifact=ArtifactResponse.model_validate(replay_artifact.model_dump()),
                )
            )

    package, generation_metadata = interview_prep_service.generate_with_trace(
        company_name=workspace.company_name,
        target_role=workspace.target_role,
        resume_text=(workspace.resume.raw_text if workspace.resume else None),
        jd_analysis=workspace.job_description_analysis,
    )
    artifact = application_workspace_service.save_generated_artifact(
        application_id=application_id,
        artifact_type=ArtifactType.INTERVIEW_PREP,
        content=package.model_dump_json(),
        generation_metadata=generation_metadata,
    )
    if artifact is None:
        return _not_found_response(application_id)
    if idempotency_key:
        application_workspace_service.save_idempotency_record(
            application_id=application_id,
            endpoint=endpoint_name,
            key=idempotency_key,
            payload_hash=payload_hash,
            artifact_id=artifact.artifact_id,
        )

    return InterviewPrepDataResponse(
        data=InterviewPrepResultResponse(
            application_id=application_id,
            interview_prep=InterviewPrepPackageResponse.model_validate(package.model_dump()),
            artifact=ArtifactResponse.model_validate(artifact.model_dump()),
        )
    )


@router.get("/{application_id}/workflow-state", response_model=WorkflowStateDataResponse)
async def get_application_workflow_state(
    application_id: str,
) -> WorkflowStateDataResponse | JSONResponse:
    """Read workflow step states for one application workspace."""
    workflow_state = application_workspace_service.get_workflow_state(application_id)
    if workflow_state is None:
        return _not_found_response(application_id)

    payload = WorkflowStateResponse(
        application_id=application_id,
        workflow_state=[item.model_dump() for item in workflow_state],
    )
    return WorkflowStateDataResponse(data=payload)


def _not_found_response(application_id: str) -> JSONResponse:
    """Build the standardized not-found response payload."""
    error_payload = ErrorResponse(
        error=ErrorObject(
            code="workspace_not_found",
            message="Application workspace does not exist.",
            details={"application_id": application_id},
        )
    )
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content=error_payload.model_dump())


def _conflict_response(code: str, message: str, details: dict[str, str]) -> JSONResponse:
    error_payload = ErrorResponse(
        error=ErrorObject(
            code=code,
            message=message,
            details=details,
        )
    )
    return JSONResponse(status_code=status.HTTP_409_CONFLICT, content=error_payload.model_dump())


def _bad_request_response(
    code: str,
    application_id: str,
    message_override: str | None = None,
) -> JSONResponse:
    """Build standardized bad request response payload."""
    messages = {
        "resume_not_selected": "Resume must be selected before this action.",
        "jd_analysis_required": "JD analysis must be completed before this action.",
        "resume_polish_required": "Resume polish must be completed before PDF export.",
        "resume_file_missing": "Resume file is required.",
        "unsupported_resume_type": "Resume file must be PDF or DOCX.",
        "resume_file_too_large": "Resume file exceeds upload size limit.",
        "resume_file_empty": "Uploaded resume file is empty.",
        "resume_extraction_failed": "Resume file could not be parsed.",
        "resume_extraction_empty_text": "Resume extraction resulted in empty text.",
        "resume_extraction_dependency_missing": "Resume extraction dependency is missing.",
    }
    error_payload = ErrorResponse(
        error=ErrorObject(
            code=code,
            message=message_override or messages.get(code, "Request cannot be processed in current state."),
            details={"application_id": application_id},
        )
    )
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content=error_payload.model_dump())


def _idempotency_payload_hash(endpoint: str, payload: dict[str, object]) -> str:
    normalized = {"endpoint": endpoint, "payload": payload}
    encoded = json.dumps(normalized, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _mime_type_from_extension(extension: str) -> str:
    if extension == ".pdf":
        return "application/pdf"
    return "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
