"""
Audit logging functionality.
"""
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from src.db.init_db import SessionLocal, ModerationLog, AppealLog
from src.models import ModerationResult, AppealRequest, AppealResult

logger = logging.getLogger(__name__)


class AuditLogger:
    """Logs moderation decisions and appeals to database."""
    
    def __init__(self):
        self.session: Optional[Session] = None
    
    def _get_session(self) -> Session:
        """Get or create database session."""
        if self.session is None:
            self.session = SessionLocal()
        return self.session
    
    def log_decision(self, result: ModerationResult) -> bool:
        """
        Log a moderation decision to the database.
        
        Args:
            result: ModerationResult to log
            
        Returns:
            True if successful, False otherwise
        """
        try:
            session = self._get_session()
            
            # Convert violations to dict for JSON storage
            violations_data = [
                {
                    'violation_type': v.violation_type.value,
                    'confidence': v.confidence,
                    'severity': v.severity.value,
                    'details': v.details,
                    'evidence': v.evidence
                }
                for v in result.violations
            ]
            
            # Create log entry
            log_entry = ModerationLog(
                content_id=result.content_id,
                content_text=result.original_text,
                content_type=result.content_type.value,
                user_id=result.user_id,
                decision=result.decision.value,
                severity=result.severity.value,
                confidence_score=result.confidence_score,
                reasoning=result.reasoning,
                recommended_action=result.recommended_action,
                review_required=result.review_required,
                appeals_allowed=result.appeals_allowed,
                escalated=result.metadata.get('escalate', False),
                toxicity_score=result.metadata.get('toxicity_score', 0.0),
                spam_score=result.metadata.get('spam_score', 0.0),
                profanity_score=result.metadata.get('profanity_score', 0.0),
                pii_detected=result.metadata.get('pii_detected', False),
                violations=violations_data,
                extra_metadata=result.metadata
            )
            
            session.add(log_entry)
            session.commit()
            
            logger.info(f"Logged decision for content: {result.content_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error logging decision: {e}")
            if self.session:
                self.session.rollback()
            return False
    
    def log_appeal(self, appeal: AppealRequest) -> str:
        """
        Log an appeal request.
        
        Args:
            appeal: AppealRequest to log
            
        Returns:
            Appeal ID if successful, empty string otherwise
        """
        try:
            session = self._get_session()
            
            # Generate appeal ID
            import uuid
            appeal_id = f"appeal_{uuid.uuid4().hex[:12]}"
            
            # Create appeal entry
            appeal_entry = AppealLog(
                appeal_id=appeal_id,
                decision_id=appeal.decision_id,
                user_id=appeal.user_id,
                reason=appeal.reason,
                additional_context=appeal.additional_context,
                appeal_decision="PENDING",
                submitted_at=appeal.submitted_at
            )
            
            session.add(appeal_entry)
            session.commit()
            
            logger.info(f"Logged appeal: {appeal_id}")
            return appeal_id
            
        except Exception as e:
            logger.error(f"Error logging appeal: {e}")
            if self.session:
                self.session.rollback()
            return ""
    
    def update_appeal(self, appeal_result: AppealResult) -> bool:
        """
        Update an appeal with decision.
        
        Args:
            appeal_result: AppealResult with decision
            
        Returns:
            True if successful, False otherwise
        """
        try:
            session = self._get_session()
            
            # Find appeal
            appeal = session.query(AppealLog).filter(
                AppealLog.appeal_id == appeal_result.appeal_id
            ).first()
            
            if not appeal:
                logger.error(f"Appeal not found: {appeal_result.appeal_id}")
                return False
            
            # Update appeal
            appeal.appeal_decision = appeal_result.appeal_decision.value
            appeal.new_decision = appeal_result.new_decision.value if appeal_result.new_decision else None
            appeal.reviewer_notes = appeal_result.reviewer_notes
            appeal.reviewed_by = appeal_result.reviewed_by
            appeal.reviewed_at = appeal_result.reviewed_at
            
            session.commit()
            
            logger.info(f"Updated appeal: {appeal_result.appeal_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating appeal: {e}")
            if self.session:
                self.session.rollback()
            return False
    
    def get_decision(self, content_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a moderation decision by content ID.
        
        Args:
            content_id: The content ID to look up
            
        Returns:
            Decision dict if found, None otherwise
        """
        try:
            session = self._get_session()
            
            log = session.query(ModerationLog).filter(
                ModerationLog.content_id == content_id
            ).first()
            
            if not log:
                return None
            
            return {
                'content_id': log.content_id,
                'decision': log.decision,
                'severity': log.severity,
                'confidence_score': log.confidence_score,
                'reasoning': log.reasoning,
                'recommended_action': log.recommended_action,
                'violations': log.violations,
                'created_at': log.created_at.isoformat(),
                'user_id': log.user_id,
                'content_type': log.content_type
            }
            
        except Exception as e:
            logger.error(f"Error retrieving decision: {e}")
            return None
    
    def get_recent_decisions(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent moderation decisions.
        
        Args:
            limit: Maximum number of decisions to return
            
        Returns:
            List of decision dicts
        """
        try:
            session = self._get_session()
            
            logs = session.query(ModerationLog).order_by(
                ModerationLog.created_at.desc()
            ).limit(limit).all()
            
            return [
                {
                    'content_id': log.content_id,
                    'decision': log.decision,
                    'severity': log.severity,
                    'confidence_score': log.confidence_score,
                    'created_at': log.created_at.isoformat(),
                    'user_id': log.user_id,
                    'content_preview': log.content_text[:100] + '...' if len(log.content_text) > 100 else log.content_text
                }
                for log in logs
            ]
            
        except Exception as e:
            logger.error(f"Error retrieving recent decisions: {e}")
            return []
    
    def close(self):
        """Close database session."""
        if self.session:
            self.session.close()
            self.session = None
