from __future__ import annotations
import uuid
from datetime import datetime
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field, HttpUrl, field_validator, model_validator

class ConsentType(str, Enum):
    explicit  = "explicit"
    implicit  = "implicit"
    delegated = "delegated"


class ConsentStatus(str, Enum):
    requested = "REQUESTED"
    granted   = "GRANTED"
    active    = "ACTIVE"
    expired   = "EXPIRED"
    revoked   = "REVOKED"
    denied    = "DENIED"


class RegulatoryFramework(str, Enum):
    gdpr = "GDPR"
    dpdp = "DPDP"
    lgpd = "LGPD"
    pdpa = "PDPA"
    ccpa = "CCPA"


class PurposeCode(str, Enum):
    fraud_detection_training   = "fraud_detection_training"
    marketing_personalization  = "marketing_personalization"
    product_recommendation     = "product_recommendation"
    search_ranking             = "search_ranking"
    price_optimization         = "price_optimization"
    risk_assessment            = "risk_assessment"
    drug_response_research     = "drug_response_research"
    urban_planning             = "urban_planning"
    infrastructure_optimization = "infrastructure_optimization"
    public_health_research     = "public_health_research"
    anomaly_detection          = "anomaly_detection"
    benchmarking               = "benchmarking"



class DataScope(BaseModel):
    categories:  list[str]       = Field(..., min_length=1)
    date_range:  str | None      = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}/\d{4}-\d{2}-\d{2}$")
    fields:      list[str] | None = None

    model_config = {"json_schema_extra": {
        "example": {
            "categories": ["transaction_history"],
            "date_range":  "2025-01-01/2026-12-31",
            "fields":      ["amount", "merchant_id", "timestamp"],
        }
    }}


class DownstreamRights(BaseModel):
    model_training:             bool = Field(..., description="Allows use data for training models")
    sharing_with_third_parties: bool = Field(default=False)
    retention_days:             int  = Field(..., ge=1, le=3650)

    model_config = {"json_schema_extra": {
        "example": {
            "model_training": True,
            "sharing_with_third_parties": False,
            "retention_days": 365,
        }
    }}


class ConsentArtifact(BaseModel):
    context: str = Field(
        default="https://consent-vocab.org/v1/context.json",
        alias="@context",
        description="Semantic vocabulary JSON-LD",
    )

    type: str = Field(
        default="ConsentArtifact",
        alias="@type",
        description="Document type JSON-LD",
    )
    
    artifact_id: str = Field(
        default_factory=lambda: str(uuid.uuid4()),
        description="Unique UUID",
    )

    version: str = Field(
        default="1.0",
        description="version",
    )

    grantor_id: str = Field(
        ...,
        description="Pseudonymized identity of the consenting user",
        examples=["usr_7f8e9d2a3b4c"],
    )
    
    grantee_id: str = Field(
        ...,
        description="Identity of the data consumer",
        examples=["org_acme_fraud_team"],
    )

    data_scope: DataScope = Field(
        ...,
        description="categories, dates, fields",
    )

    purpose: list[PurposeCode] = Field(
        ...,
        min_length=1,
        description="Authorized purposes, MECE taxonomy of 12 codes",
    )

    consent_type: ConsentType = Field(
        ...,
        description="explicit | implicit | delegated",
    )

    granted_at: datetime | None = Field(
        default=None,
        description="UTC timestamp of when the user granted consent",
    )

    expires_at: datetime | None = Field(
        default=None,
        description="UTC expiration timestamp, temporal purpose limitation",
    )

    revocation_url: str | None = Field(
        default=None,
        description="Endpoint to revoke this specific artifact",
        examples=["https://api.datapact.io/api/v1/consent/3f7a9c12/revoke"],
    )

    signature: str | None = Field(
        default=None,
        description="Ed25519 signature in base64, generated upon GRANT",
    )
    
    regulatory_framework: RegulatoryFramework = Field(
        ...,
        description="GDPR | DPDP | LGPD | PDPA | CCPA",
    )

    downstream_rights: DownstreamRights = Field(
        ...,
        description="What the grantee is allowed to do with model outputs",
    )

    model_config = {
        "populate_by_name": True,
        "json_schema_extra": {
            "example": {
                "@context":    "https://consent-vocab.org/v1/context.json",
                "@type":       "ConsentArtifact",
                "artifact_id": "3f7a9c12-e8b4-4d21-a563-9f1d02b7e804",
                "version":     "1.0",
                "grantor_id":  "usr_7f8e9d2a3b4c",
                "grantee_id":  "org_acme_fraud_team",
                "data_scope": {
                    "categories": ["transaction_history"],
                    "date_range": "2025-01-01/2026-12-31",
                    "fields":     ["amount", "merchant_id", "timestamp"],
                },
                "purpose":              ["fraud_detection_training"],
                "consent_type":         "explicit",
                "granted_at":           "2026-04-09T10:30:00Z",
                "expires_at":           "2027-04-09T10:30:00Z",
                "revocation_url":       "https://api.datapact.io/api/v1/consent/3f7a9c12/revoke",
                "signature":            None,
                "regulatory_framework": "GDPR",
                "downstream_rights": {
                    "model_training":             True,
                    "sharing_with_third_parties": False,
                    "retention_days":             365,
                },
            }
        },
    }

    @field_validator("expires_at")
    @classmethod
    def expires_must_be_future(cls, v: datetime | None) -> datetime | None:
        if v and v < datetime.utcnow():
            raise ValueError("expires_at must be a future date")
        return v

    @model_validator(mode="after")
    def expires_after_granted(self) -> ConsentArtifact:
        if self.granted_at and self.expires_at:
            if self.expires_at <= self.granted_at:
                raise ValueError("expires_at must be later than granted_at")
        return self

class ConsentRequest(BaseModel):
    """Body del POST /api/v1/consent/request"""
    grantor_id:             str
    grantee_id:             str
    data_scope:             DataScope
    purpose:                list[PurposeCode]
    consent_type:           ConsentType
    expires_at:             datetime
    regulatory_framework:   RegulatoryFramework
    downstream_rights:      DownstreamRights


class ConsentResponse(BaseModel):
    """Respuesta estándar con el artefacto completo"""
    artifact:   ConsentArtifact
    status:     ConsentStatus
    message:    str


class ValidationResponse(BaseModel):
    """Respuesta del GET /validate"""
    is_valid:    bool
    artifact_id: str | None = None
    reason:      str | None = None