"""Application workspace service."""

from datetime import UTC, datetime
from enum import Enum
from uuid import uuid4

from app.core.config import settings
from app.domain.models.application_workspace import ApplicationWorkspace
from app.domain.models.artifact import GeneratedArtifact
from app.domain.models.company_intel import CompanyIntel
from app.domain.models.enums import ArtifactType, ResumeSource, WorkflowProgress, WorkflowStep
from app.domain.models.generation_metadata import GenerationMetadata
from app.domain.models.idempotency import IdempotencyRecord
from app.domain.models.job_description import JobDescriptionAnalysis
from app.domain.models.resume_polish import ResumePolishResult
from app.domain.models.resume import ResumeProfile
from app.domain.models.workflow import WorkflowStepState
from app.core.logging import get_logger, log_event
from app.infra.repositories.workspace_repository import WorkspaceRepository, workspace_repository

_logger = get_logger(__name__)


class IdempotencyStatus(str, Enum):
    """Outcome of idempotency key check."""

    NOT_FOUND = "not_found"
    REPLAY = "replay"
    CONFLICT = "conflict"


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
        mime_type: str | None = None,
        file_size_bytes: int | None = None,
    ) -> ApplicationWorkspace | None:
        """Persist selected resume source under workspace."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return None

        resolved_resume_id = resume_id or f"resume_{uuid4().hex}"
        before = self._snapshot_progress(workspace.workflow_state)
        workspace.resume = ResumeProfile(
            resume_id=resolved_resume_id,
            source=source,
            raw_text=raw_text,
            file_name=file_name,
            mime_type=mime_type,
            file_size_bytes=file_size_bytes,
        )
        self._mark_step_done(workspace.workflow_state, WorkflowStep.RESUME_SELECTED)
        self._assert_only_expected_step_progressed(
            before=before,
            after=self._snapshot_progress(workspace.workflow_state),
            expected_steps={WorkflowStep.RESUME_SELECTED},
        )
        return self._repository.save(workspace)

    def upload_resume_file_metadata(
        self,
        application_id: str,
        *,
        file_name: str,
        mime_type: str,
        file_size_bytes: int,
        raw_text: str,
    ) -> ApplicationWorkspace | None:
        """Persist uploaded resume file metadata under workspace."""
        return self.select_resume_source(
            application_id=application_id,
            source=ResumeSource.UPLOAD,
            resume_id=None,
            raw_text=raw_text,
            file_name=file_name,
            mime_type=mime_type,
            file_size_bytes=file_size_bytes,
        )

    def save_job_description_analysis(
        self,
        application_id: str,
        analysis: JobDescriptionAnalysis,
    ) -> ApplicationWorkspace | None:
        """Persist job description analysis under workspace."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return None

        before = self._snapshot_progress(workspace.workflow_state)
        workspace.job_description_analysis = analysis
        self._mark_step_done(workspace.workflow_state, WorkflowStep.JD_ANALYZED)
        self._assert_only_expected_step_progressed(
            before=before,
            after=self._snapshot_progress(workspace.workflow_state),
            expected_steps={WorkflowStep.JD_ANALYZED},
        )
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

        before = self._snapshot_progress(workspace.workflow_state)
        workspace.resume_polish_result = polish_result
        self._mark_step_done(workspace.workflow_state, WorkflowStep.RESUME_POLISHED)
        self._assert_only_expected_step_progressed(
            before=before,
            after=self._snapshot_progress(workspace.workflow_state),
            expected_steps={WorkflowStep.RESUME_POLISHED},
        )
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

    def save_company_intel(
        self,
        application_id: str,
        company_intel: CompanyIntel,
    ) -> ApplicationWorkspace | None:
        """Persist company intelligence under workspace."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return None

        before = self._snapshot_progress(workspace.workflow_state)
        workspace.company_intel = company_intel
        self._mark_step_done(workspace.workflow_state, WorkflowStep.COMPANY_INTEL_FETCHED)
        self._assert_only_expected_step_progressed(
            before=before,
            after=self._snapshot_progress(workspace.workflow_state),
            expected_steps={WorkflowStep.COMPANY_INTEL_FETCHED},
        )
        return self._repository.save(workspace)

    def save_generated_artifact(
        self,
        application_id: str,
        artifact_type: ArtifactType,
        content: str,
        generation_metadata: GenerationMetadata,
    ) -> GeneratedArtifact | None:
        """Persist one generated communication artifact under workspace."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return None

        existing_versions = [
            item.version for item in workspace.artifacts if item.artifact_type == artifact_type
        ]
        next_version = (max(existing_versions) if existing_versions else 0) + 1
        before = self._snapshot_progress(workspace.workflow_state)
        artifact = GeneratedArtifact(
            artifact_id=f"artifact_{uuid4().hex}",
            application_id=application_id,
            artifact_type=artifact_type,
            step_name=self._step_for_artifact(artifact_type),
            content=content,
            version=next_version,
            created_at=datetime.now(UTC),
            generation_metadata=generation_metadata,
        )
        workspace.artifacts.append(artifact)
        self._mark_step_done(workspace.workflow_state, artifact.step_name)
        self._assert_only_expected_step_progressed(
            before=before,
            after=self._snapshot_progress(workspace.workflow_state),
            expected_steps={artifact.step_name},
        )
        self._repository.save(workspace)
        return artifact

    def get_idempotent_artifact(
        self,
        application_id: str,
        endpoint: str,
        key: str,
        payload_hash: str,
    ) -> tuple[IdempotencyStatus, GeneratedArtifact | None]:
        """Resolve existing idempotent response for a key or detect conflict."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return IdempotencyStatus.NOT_FOUND, None

        now = datetime.now(UTC)
        self._prune_expired_idempotency_records(workspace, now)
        record = self._find_idempotency_record(workspace, endpoint=endpoint, key=key)
        if record is None:
            self._repository.save(workspace)
            return IdempotencyStatus.NOT_FOUND, None

        if record.payload_hash != payload_hash:
            return IdempotencyStatus.CONFLICT, None

        artifact = next(
            (item for item in workspace.artifacts if item.artifact_id == record.artifact_id),
            None,
        )
        if artifact is None:
            workspace.idempotency_records = [
                item
                for item in workspace.idempotency_records
                if not (item.endpoint == endpoint and item.key == key)
            ]
            self._repository.save(workspace)
            return IdempotencyStatus.NOT_FOUND, None
        self._repository.save(workspace)
        return IdempotencyStatus.REPLAY, artifact

    def save_idempotency_record(
        self,
        application_id: str,
        endpoint: str,
        key: str,
        payload_hash: str,
        artifact_id: str,
    ) -> None:
        """Persist idempotency result for one key/endpoint/application scope."""
        workspace = self.get_workspace(application_id)
        if workspace is None:
            return

        now = datetime.now(UTC)
        self._prune_expired_idempotency_records(workspace, now)
        workspace.idempotency_records = [
            item
            for item in workspace.idempotency_records
            if not (item.endpoint == endpoint and item.key == key)
        ]
        ttl_seconds = max(0, settings.idempotency_key_ttl_seconds)
        workspace.idempotency_records.append(
            IdempotencyRecord(
                key=key,
                endpoint=endpoint,
                payload_hash=payload_hash,
                artifact_id=artifact_id,
                created_at=now,
                expires_at=now.replace(microsecond=0)
                if ttl_seconds == 0
                else datetime.fromtimestamp(now.timestamp() + ttl_seconds, tz=UTC),
            )
        )
        self._repository.save(workspace)

    @staticmethod
    def _prune_expired_idempotency_records(workspace: ApplicationWorkspace, now: datetime) -> None:
        workspace.idempotency_records = [
            item for item in workspace.idempotency_records if item.expires_at > now
        ]

    @staticmethod
    def _find_idempotency_record(
        workspace: ApplicationWorkspace, *, endpoint: str, key: str
    ) -> IdempotencyRecord | None:
        return next(
            (
                item
                for item in workspace.idempotency_records
                if item.endpoint == endpoint and item.key == key
            ),
            None,
        )

    @staticmethod
    def _step_for_artifact(artifact_type: ArtifactType) -> WorkflowStep:
        if artifact_type == ArtifactType.INTERVIEW_PREP:
            return WorkflowStep.INTERVIEW_PREP_GENERATED
        return WorkflowStep.COMMUNICATION_GENERATED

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
                previous = item.progress
                item.progress = WorkflowProgress.DONE
                item.updated_at = now
                log_event(
                    _logger,
                    level=20,
                    event="workflow_transition",
                    step=step.value,
                    from_progress=previous.value,
                    to_progress=item.progress.value,
                    updated_at=now.isoformat(),
                )
                return

    @staticmethod
    def _snapshot_progress(
        workflow_state: list[WorkflowStepState],
    ) -> dict[WorkflowStep, WorkflowProgress]:
        return {item.step: item.progress for item in workflow_state}

    @staticmethod
    def _assert_only_expected_step_progressed(
        before: dict[WorkflowStep, WorkflowProgress],
        after: dict[WorkflowStep, WorkflowProgress],
        expected_steps: set[WorkflowStep],
    ) -> None:
        changed_steps = {
            step for step, previous_progress in before.items() if after.get(step) != previous_progress
        }
        unexpected = changed_steps - expected_steps
        if unexpected:
            step_list = ", ".join(sorted(item.value for item in unexpected))
            raise RuntimeError(f"Implicit step progression detected: {step_list}")


application_workspace_service = ApplicationWorkspaceService(workspace_repository)
