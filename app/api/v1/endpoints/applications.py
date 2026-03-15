"""Application workspace lifecycle endpoints."""

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse

from app.api.v1.schemas.application import (
    ApplicationCreateRequest,
    ApplicationWorkspaceDataResponse,
    ApplicationWorkspaceResponse,
    JobDescriptionAnalysisDataResponse,
    JobDescriptionAnalysisResultResponse,
    JobDescriptionAnalysisResponse,
    JobDescriptionAnalyzeRequest,
    ResumeExportPdfDataResponse,
    ResumeExportPdfResponse,
    ResumePolishResultDataResponse,
    ResumePolishResultResponse,
    ResumeSelectRequest,
    WorkflowStateDataResponse,
    WorkflowStateResponse,
)
from app.api.v1.schemas.common import ErrorObject, ErrorResponse
from app.domain.services.application_workspace_service import application_workspace_service
from app.domain.services.job_description_service import job_description_service
from app.domain.services.resume_polish_service import resume_polish_service

router = APIRouter(prefix="/applications", tags=["applications"])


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
        data=ApplicationWorkspaceResponse.model_validate(workspace.model_dump())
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
        data=ApplicationWorkspaceResponse.model_validate(workspace.model_dump())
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
        data=ApplicationWorkspaceResponse.model_validate(workspace.model_dump())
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


def _bad_request_response(code: str, application_id: str) -> JSONResponse:
    """Build standardized bad request response payload."""
    messages = {
        "resume_not_selected": "Resume must be selected before this action.",
        "jd_analysis_required": "JD analysis must be completed before this action.",
        "resume_polish_required": "Resume polish must be completed before PDF export.",
    }
    error_payload = ErrorResponse(
        error=ErrorObject(
            code=code,
            message=messages.get(code, "Request cannot be processed in current state."),
            details={"application_id": application_id},
        )
    )
    return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content=error_payload.model_dump())
