"""Workflow state models."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.domain.models.enums import WorkflowProgress, WorkflowStep


class WorkflowStepState(BaseModel):
    """Current state for one step in the application workflow."""

    model_config = ConfigDict(extra="forbid")

    step: WorkflowStep
    progress: WorkflowProgress
    updated_at: datetime
