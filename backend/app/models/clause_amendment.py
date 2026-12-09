"""Persistence models for proposed contract clause amendments."""
from datetime import datetime, timezone
from sqlalchemy import Column, DateTime, Integer, String, Text, JSON

from app.database import Base


class ClauseAmendment(Base):
    __tablename__ = "clause_amendments"

    id = Column(Integer, primary_key=True, index=True)
    matter_id = Column(String(100), nullable=False, index=True)
    contract_id = Column(String(100), nullable=False, index=True)
    clause_type = Column(String(50), nullable=False, default="CONFIDENTIALITY")
    creation_method = Column(String(20), nullable=False)
    original_clause = Column(Text, nullable=False, default="")
    contract_text = Column(Text, nullable=False, default="")
    proposed_clause = Column(Text, nullable=False)
    purpose = Column(Text, nullable=False, default="")
    duration = Column(String(200), nullable=False, default="")
    evidence_references = Column(JSON, nullable=False, default=list)
    evidence_status = Column(String(40), nullable=False, default="NOT_CHECKED")
    validation_notes = Column(JSON, nullable=False, default=list)
    review_status = Column(String(30), nullable=False, default="DRAFT", index=True)
    version_number = Column(Integer, nullable=False, default=0)
    reviewer_id = Column(String(120), nullable=True)
    reviewer_comments = Column(Text, nullable=False, default="")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
