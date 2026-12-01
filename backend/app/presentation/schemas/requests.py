"""ViewModels / Schemas Pydantic para validacion de entrada en controladores MVC."""

from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=4)


class RegisterUserRequest(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=160)
    password: str = Field(..., min_length=8, max_length=128)
    role_code: str = Field(..., min_length=2, max_length=32)


class UpdateControlAssessmentRequest(BaseModel):
    status_code: str = Field(..., min_length=2, max_length=32)
    notes: Optional[str] = None
    justification_soa: Optional[str] = None


class AddControlEvidenceRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=200)
    description: Optional[str] = None
    reference_url: Optional[str] = Field(default=None, max_length=512)
    evidence_type: str = Field(default="DOCUMENT", max_length=48)


class CreateAssetRequest(BaseModel):
    code: str = Field(..., min_length=2, max_length=48)
    name: str = Field(..., min_length=2, max_length=180)
    description: Optional[str] = None
    asset_type_code: str = Field(..., min_length=2, max_length=32)
    criticality_code: str = Field(..., min_length=2, max_length=32)
    hostname_or_ip: Optional[str] = Field(default=None, max_length=180)
    environment: str = Field(default="PRODUCTION", max_length=48)
    iso_control_codes: List[str] = Field(default_factory=list)


class CreateRiskRequest(BaseModel):
    code: str = Field(..., min_length=2, max_length=48)
    title: str = Field(..., min_length=3, max_length=220)
    threat_description: str = Field(..., min_length=5)
    vulnerability_description: str = Field(..., min_length=5)
    asset_id: int = Field(..., ge=1)
    inherent_likelihood: int = Field(..., ge=1, le=5)
    inherent_impact: int = Field(..., ge=1, le=5)
    residual_likelihood: int = Field(..., ge=1, le=5)
    residual_impact: int = Field(..., ge=1, le=5)
    treatment_code: str = Field(..., min_length=2, max_length=32)
    treatment_plan: Optional[str] = None
    iso_control_codes: List[str] = Field(default_factory=list)


class UpdateRiskRequest(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=220)
    threat_description: Optional[str] = None
    vulnerability_description: Optional[str] = None
    inherent_likelihood: Optional[int] = Field(default=None, ge=1, le=5)
    inherent_impact: Optional[int] = Field(default=None, ge=1, le=5)
    residual_likelihood: Optional[int] = Field(default=None, ge=1, le=5)
    residual_impact: Optional[int] = Field(default=None, ge=1, le=5)
    treatment_code: Optional[str] = None
    treatment_plan: Optional[str] = None
    iso_control_codes: Optional[List[str]] = None


class AssistRiskAIRequest(BaseModel):
    asset_id: int = Field(..., ge=1)
    threat_description: str = Field(..., min_length=5)
    vulnerability_description: str = Field(..., min_length=5)


class GenerateReportRequest(BaseModel):
    title: str = Field(..., min_length=4, max_length=220)
    include_ai_summary: bool = Field(default=True)

