"""
LangGraph state management for content moderation.
"""
from typing import TypedDict, List, Optional, Dict, Any
from src.models import ContentInput, Violation, Decision, Severity


class ModerationState(TypedDict):
    """State maintained throughout the moderation workflow."""
    
    # Input
    content: ContentInput
    content_id: str
    
    # Analysis results
    violations: List[Violation]
    toxicity_score: float
    spam_score: float
    profanity_score: float
    pii_detected: bool
    
    # Decision
    decision: Optional[Decision]
    severity: Severity
    confidence: float
    reasoning: str
    recommended_action: str
    
    # Workflow control
    requires_human_review: bool
    escalate: bool
    allow_appeals: bool
    
    # Metadata
    processing_steps: List[str]
    timestamps: Dict[str, str]
    error: Optional[str]
