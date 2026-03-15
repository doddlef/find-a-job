"""Shared enums used by domain models."""

from enum import Enum


class ResumeSource(str, Enum):
    UPLOAD = "upload"
    PRE_STORED = "pre_stored"


class PriorityLevel(str, Enum):
    MUST_HAVE = "must_have"
    IMPORTANT = "important"
    NICE_TO_HAVE = "nice_to_have"


class WorkflowStep(str, Enum):
    RESUME_SELECTED = "resume_selected"
    JD_ANALYZED = "jd_analyzed"
    RESUME_POLISHED = "resume_polished"
    COMPANY_INTEL_FETCHED = "company_intel_fetched"
    COMMUNICATION_GENERATED = "communication_generated"
    INTERVIEW_PREP_GENERATED = "interview_prep_generated"


class WorkflowProgress(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    DONE = "done"


class ArtifactType(str, Enum):
    COVER_LETTER = "cover_letter"
    COLD_MESSAGE = "cold_message"
    INTERVIEW_PREP = "interview_prep"
