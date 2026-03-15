"""Application workspace service."""

from datetime import UTC, datetime
from uuid import uuid4

from app.domain.models.application_workspace import ApplicationWorkspace
from app.domain.models.enums import ResumeSource, WorkflowProgress, WorkflowStep
from app.domain.models.job_description import JobDescriptionAnalysis
from app.domain.models.resume_polish import ResumePolishResult
from app.domain.models.resume import ResumeProfile
from app.domain.models.workflow import WorkflowStepState
from app.infra.repositories.workspace_repository import WorkspaceRepository, workspace_repository


class ApplicationWorkspaceService:
    """Handles workspace lifecycle operations."""

    def __init__(self, repository: WorkspaceRepository) -> None:
        self._repository = repository

    def create_workspace(self, target_role: str, company_name: str) -> ApplicationWorkspace:
        """Create and persist a new application workspace."""
        now = datetime.now(UTC)
        workspace = ApplicationWorkspace(
            application_id=f"app_{uuid4().hex}",
            target_role=target_role,
            company_name=company_name,
            created_at=now,
            workflow_state=self._initial_workflow_state(now),
        )
        return self._repository.save(workspace)

    def get_workspace(self, application_id: str) -> ApplicationWorkspace | None:
        """Get a workspace by application id."""
        return self._repository.get(application_id)

    def get_workflow_state(self, application_id: str) -> list[WorkflowStepState] | None:
        """Get workflow state by application id."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return None
        return workspace.workflow_state

    def select_resume_source(
        self,
        application_id: str,
        source: ResumeSource,
        resume_id: str | None,
        raw_text: str | None,
        file_name: str | None,
    ) -> ApplicationWorkspace | None:
        """Persist selected resume source under workspace."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return None

        resolved_resume_id = resume_id or f"resume_{uuid4().hex}"
        workspace.resume = ResumeProfile(
            resume_id=resolved_resume_id,
            source=source,
            raw_text=raw_text,
            file_name=file_name,
        )
        self._mark_step_done(workspace.workflow_state, WorkflowStep.RESUME_SELECTED)
        return self._repository.save(workspace)

    def save_job_description_analysis(
        self,
        application_id: str,
        analysis: JobDescriptionAnalysis,
    ) -> ApplicationWorkspace | None:
        """Persist job description analysis under workspace."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return None

        workspace.job_description_analysis = analysis
        self._mark_step_done(workspace.workflow_state, WorkflowStep.JD_ANALYZED)
        return self._repository.save(workspace)

    def save_resume_polish_result(
        self,
        application_id: str,
        polish_result: ResumePolishResult,
    ) -> ApplicationWorkspace | None:
        """Persist resume polish result under workspace."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return None

        workspace.resume_polish_result = polish_result
        self._mark_step_done(workspace.workflow_state, WorkflowStep.RESUME_POLISHED)
        return self._repository.save(workspace)

    def can_polish_resume(self, application_id: str) -> tuple[bool, str | None]:
        """Validate prerequisites for resume polishing."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return False, "workspace_not_found"
        if workspace.resume is None:
            return False, "resume_not_selected"
        if workspace.job_description_analysis is None:
            return False, "jd_analysis_required"
        return True, None

    def can_export_polished_resume(self, application_id: str) -> tuple[bool, str | None]:
        """Validate prerequisites for PDF export."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return False, "workspace_not_found"
        if workspace.resume_polish_result is None:
            return False, "resume_polish_required"
        return True, None

    @staticmethod
    def _initial_workflow_state(now: datetime) -> list[WorkflowStepState]:
        """Create default pending workflow state for all steps."""
        return [
            WorkflowStepState(step=step, progress=WorkflowProgress.PENDING, updated_at=now)
            for step in WorkflowStep
        ]

    @staticmethod
    def _mark_step_done(workflow_state: list[WorkflowStepState], step: WorkflowStep) -> None:
        """Mark one workflow step as done."""
        now = datetime.now(UTC)
        for item in workflow_state:
            if item.step == step:
                item.progress = WorkflowProgress.DONE
                item.updated_at = now
                return


application_workspace_service = ApplicationWorkspaceService(workspace_repository)
