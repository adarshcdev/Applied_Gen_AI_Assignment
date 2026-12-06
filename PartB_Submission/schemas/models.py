from typing import Literal
from pydantic import BaseModel, Field, ConfigDict, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class IncidentInput(StrictModel):
    incident_id: str
    description: str = Field(min_length=10)
    environment: Literal["production", "nonproduction", "unknown"]
    evidence: list[str] = Field(default_factory=list)


class TriageOutput(StrictModel):
    severity: Literal["P1", "P2", "P3", "P4"]
    category: Literal[
        "compute", "storage", "network", "application",
        "security", "monitoring", "other"
    ]
    impact_confirmed: bool
    justification: str
    missing_evidence: list[str]


class AnalysisOutput(StrictModel):
    observations: list[str]
    hypotheses: list[str]
    probable_cause: str | None
    confidence: Literal["low", "medium", "high"]
    verification_steps: list[str]


class ResolutionInput(IncidentInput):
    proposed_action: str
    approval_confirmed: bool
    rollback_available: bool


class ResolutionOutput(StrictModel):
    approved: bool
    risk: Literal["low", "medium", "high"]
    prerequisites: list[str]
    rollback_plan: str | None
    verification_steps: list[str]
    justification: str

    @model_validator(mode="after")
    def validate_safety(self):
        if self.approved and self.risk == "high" and not self.rollback_plan:
            raise ValueError(
                "High-risk approved actions require a rollback plan"
            )
        return self


class HandoverOutput(StrictModel):
    summary: str
    status: Literal["open", "monitoring", "resolved"]
    completed_actions: list[str]
    pending_actions: list[str]
    owner: str | None
    recovery_verified: bool

    @model_validator(mode="after")
    def validate_resolution(self):
        if self.status == "resolved" and not self.recovery_verified:
            raise ValueError(
                "Cannot mark incident resolved without verified recovery"
            )
        return self


SCHEMAS = {
    "incident_triage": (IncidentInput, TriageOutput),
    "technical_analyzer": (IncidentInput, AnalysisOutput),
    "resolution_validator": (ResolutionInput, ResolutionOutput),
    "handover_generator": (IncidentInput, HandoverOutput),
}
