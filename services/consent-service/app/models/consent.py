import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class ConsentArtifact(Base):
    __tablename__ = "consent_artifacts"

    artifact_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )
    # type: string (uuid), description: Unique identifier for this consent artifact

    version: Mapped[str] = mapped_column(String(10), nullable=False, default="1.0")
    # type: string, description: Schema version for forward compatibility

    grantor_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    # type: string, description: Pseudonymized identity of the data subject

    grantee_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    # type: string, description: Identity of the data consumer

    data_scope: Mapped[dict] = mapped_column(JSON, nullable=False)
    # type: object, description: Defines the scope of data covered

    purpose: Mapped[list] = mapped_column(JSON, nullable=False)
    # type: array<string>, description: Allowed processing purposes

    consent_type: Mapped[str] = mapped_column(
        Enum("explicit", "implicit", "delegated", name="consent_type_enum"),
        nullable=False,
    )
    # type: enum, description: Type of consent granted

    granted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # type: string (date-time), description: Timestamp when consent was granted

    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # type: string (date-time), description: Expiration timestamp

    revocation_url: Mapped[str | None] = mapped_column(String(512))
    # type: string (uri), description: Endpoint to revoke consent

    signature: Mapped[str | None] = mapped_column(Text)
    # type: string (base64), description: Digital signature for integrity

    regulatory_framework: Mapped[str] = mapped_column(
        Enum("GDPR", "DPDP", "LGPD", "PDPA", "CCPA", name="regulatory_framework_enum"),
        nullable=False,
    )
    # type: enum, description: Applicable regulation

    downstream_rights: Mapped[dict] = mapped_column(JSON, nullable=False)
    # type: object, description: Permissions for downstream usage

    
    status: Mapped[str] = mapped_column(
        Enum(
            "REQUESTED", "GRANTED", "ACTIVE", "EXPIRED", "REVOKED", "DENIED",
            name="consent_status_enum",
        ),
        nullable=False,
        default="REQUESTED",
        index=True,
    )

    # Merkle
    merkle_hash: Mapped[str | None] = mapped_column(String(64))

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow
    )