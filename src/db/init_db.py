"""
Database models and setup for audit logging.
"""
import os
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Float, Integer, DateTime, Boolean, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Get database URL from environment or use default
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./data/moderation.db')

# Create engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


class ModerationLog(Base):
    """Log of moderation decisions."""
    __tablename__ = "moderation_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    content_id = Column(String, unique=True, index=True, nullable=False)
    
    # Content info
    content_text = Column(Text, nullable=False)
    content_type = Column(String, nullable=False)
    user_id = Column(String, index=True)
    language = Column(String, default="en")
    
    # Decision
    decision = Column(String, nullable=False)
    severity = Column(String, nullable=False)
    confidence_score = Column(Float, nullable=False)
    reasoning = Column(Text, nullable=False)
    recommended_action = Column(String, nullable=False)
    
    # Flags
    review_required = Column(Boolean, default=False)
    appeals_allowed = Column(Boolean, default=True)
    escalated = Column(Boolean, default=False)
    
    # Scores
    toxicity_score = Column(Float, default=0.0)
    spam_score = Column(Float, default=0.0)
    profanity_score = Column(Float, default=0.0)
    pii_detected = Column(Boolean, default=False)
    
    # Violations (stored as JSON)
    violations = Column(JSON, default=[])
    
    # Metadata - renamed to avoid conflict with SQLAlchemy metadata
    extra_metadata = Column(JSON, default={})
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AppealLog(Base):
    """Log of appeal requests."""
    __tablename__ = "appeal_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    appeal_id = Column(String, unique=True, index=True, nullable=False)
    
    # Reference to original decision
    decision_id = Column(String, index=True, nullable=False)
    
    # Appeal info
    user_id = Column(String, index=True, nullable=False)
    reason = Column(Text, nullable=False)
    additional_context = Column(Text)
    
    # Appeal decision
    appeal_decision = Column(String, default="PENDING")
    new_decision = Column(String)
    reviewer_notes = Column(Text)
    reviewed_by = Column(String)
    
    # Timestamps
    submitted_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    reviewed_at = Column(DateTime)


class QueueItem(Base):
    """Queue for content awaiting moderation or review."""
    __tablename__ = "queue"
    
    id = Column(Integer, primary_key=True, index=True)
    queue_id = Column(String, unique=True, index=True, nullable=False)
    
    # Content
    content_text = Column(Text, nullable=False)
    content_type = Column(String, nullable=False)
    user_id = Column(String, index=True)
    
    # Queue management
    priority = Column(Integer, default=0, index=True)
    status = Column(String, default="pending", index=True)  # pending, processing, completed, failed
    
    # Assignment
    assigned_to = Column(String)
    assigned_at = Column(DateTime)
    
    # Results
    decision_id = Column(String)
    
    # Metadata - renamed to avoid conflict with SQLAlchemy metadata
    extra_metadata = Column(JSON, default={})
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime)


def init_db():
    """Initialize the database (create tables)."""
    # Create data directory if it doesn't exist
    os.makedirs('data', exist_ok=True)
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully!")


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
