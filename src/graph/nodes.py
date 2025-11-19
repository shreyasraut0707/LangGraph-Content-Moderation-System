"""
LangGraph workflow nodes for content moderation.
"""
import logging
from datetime import datetime
from typing import Dict, Any, List
from src.graph.state import ModerationState
from src.engines import (
    ToxicityDetector,
    SpamDetector,
    ProfanityChecker,
    PIIDetector,
    PolicyChecker
)
from src.models import Decision, Severity, Violation

logger = logging.getLogger(__name__)


class ModerationNodes:
    """Node functions for the moderation workflow."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        
        # Initialize engines
        toxicity_threshold = self.config.get('toxicity_threshold', 0.7)
        spam_threshold = self.config.get('spam_threshold', 0.6)
        profanity_threshold = self.config.get('profanity_threshold', 0.5)
        
        self.toxicity_detector = ToxicityDetector(threshold=toxicity_threshold)
        self.spam_detector = SpamDetector(threshold=spam_threshold)
        self.profanity_checker = ProfanityChecker(threshold=profanity_threshold)
        self.pii_detector = PIIDetector()
        self.policy_checker = PolicyChecker()
    
    def preprocess(self, state: ModerationState) -> ModerationState:
        """
        Preprocess and validate input content.
        """
        logger.info(f"Preprocessing content: {state['content_id']}")
        
        state['processing_steps'].append('preprocess')
        state['timestamps']['preprocess'] = datetime.utcnow().isoformat()
        state['violations'] = []
        state['toxicity_score'] = 0.0
        state['spam_score'] = 0.0
        state['profanity_score'] = 0.0
        state['pii_detected'] = False
        state['confidence'] = 1.0
        
        # Validate content
        content = state['content']
        if not content.text or len(content.text.strip()) == 0:
            state['error'] = "Empty content"
            state['decision'] = Decision.REJECT
            state['severity'] = Severity.LOW
            state['reasoning'] = "Content cannot be empty"
            state['recommended_action'] = "Reject submission"
            
        return state
    
    def check_toxicity(self, state: ModerationState) -> ModerationState:
        """
        Check content for toxicity (hate speech, harassment, threats).
        """
        if state.get('error'):
            return state
        
        logger.info(f"Checking toxicity for: {state['content_id']}")
        state['processing_steps'].append('toxicity_check')
        state['timestamps']['toxicity_check'] = datetime.utcnow().isoformat()
        
        try:
            text = state['content'].text
            violations = self.toxicity_detector.detect(text)
            
            if violations:
                state['violations'].extend(violations)
                # Get highest toxicity score
                state['toxicity_score'] = max(v.confidence for v in violations)
                logger.info(f"Toxicity detected: {state['toxicity_score']:.2f}")
            else:
                state['toxicity_score'] = 0.0
                logger.info("No toxicity detected")
                
        except Exception as e:
            logger.error(f"Error in toxicity check: {e}")
            state['error'] = f"Toxicity check failed: {str(e)}"
        
        return state
    
    def check_spam(self, state: ModerationState) -> ModerationState:
        """
        Check content for spam indicators.
        """
        if state.get('error'):
            return state
        
        logger.info(f"Checking spam for: {state['content_id']}")
        state['processing_steps'].append('spam_check')
        state['timestamps']['spam_check'] = datetime.utcnow().isoformat()
        
        try:
            text = state['content'].text
            violations = self.spam_detector.detect(text)
            
            if violations:
                state['violations'].extend(violations)
                state['spam_score'] = violations[0].confidence
                logger.info(f"Spam detected: {state['spam_score']:.2f}")
            else:
                state['spam_score'] = 0.0
                logger.info("No spam detected")
                
        except Exception as e:
            logger.error(f"Error in spam check: {e}")
            state['error'] = f"Spam check failed: {str(e)}"
        
        return state
    
    def check_profanity(self, state: ModerationState) -> ModerationState:
        """
        Check content for profanity and inappropriate language.
        """
        if state.get('error'):
            return state
        
        logger.info(f"Checking profanity for: {state['content_id']}")
        state['processing_steps'].append('profanity_check')
        state['timestamps']['profanity_check'] = datetime.utcnow().isoformat()
        
        try:
            text = state['content'].text
            violations = self.profanity_checker.detect(text)
            
            if violations:
                state['violations'].extend(violations)
                state['profanity_score'] = violations[0].confidence
                logger.info(f"Profanity detected: {state['profanity_score']:.2f}")
            else:
                state['profanity_score'] = 0.0
                logger.info("No profanity detected")
                
        except Exception as e:
            logger.error(f"Error in profanity check: {e}")
            state['error'] = f"Profanity check failed: {str(e)}"
        
        return state
    
    def check_pii(self, state: ModerationState) -> ModerationState:
        """
        Check content for Personal Identifiable Information.
        """
        if state.get('error'):
            return state
        
        logger.info(f"Checking PII for: {state['content_id']}")
        state['processing_steps'].append('pii_check')
        state['timestamps']['pii_check'] = datetime.utcnow().isoformat()
        
        try:
            text = state['content'].text
            violations = self.pii_detector.detect(text)
            
            if violations:
                state['violations'].extend(violations)
                state['pii_detected'] = True
                logger.info("PII detected")
            else:
                state['pii_detected'] = False
                logger.info("No PII detected")
                
        except Exception as e:
            logger.error(f"Error in PII check: {e}")
            state['error'] = f"PII check failed: {str(e)}"
        
        return state
    
    def check_policy(self, state: ModerationState) -> ModerationState:
        """
        Check content against general content policies.
        """
        if state.get('error'):
            return state
        
        logger.info(f"Checking policies for: {state['content_id']}")
        state['processing_steps'].append('policy_check')
        state['timestamps']['policy_check'] = datetime.utcnow().isoformat()
        
        try:
            text = state['content'].text
            violations = self.policy_checker.detect(text)
            
            if violations:
                state['violations'].extend(violations)
                logger.info(f"Policy violations detected: {len(violations)}")
            else:
                logger.info("No policy violations")
                
        except Exception as e:
            logger.error(f"Error in policy check: {e}")
            state['error'] = f"Policy check failed: {str(e)}"
        
        return state
    
    def calculate_severity(self, state: ModerationState) -> ModerationState:
        """
        Calculate overall severity based on all violations.
        """
        logger.info(f"Calculating severity for: {state['content_id']}")
        state['processing_steps'].append('severity_calculation')
        state['timestamps']['severity_calculation'] = datetime.utcnow().isoformat()
        
        if not state['violations']:
            state['severity'] = Severity.NONE
            return state
        
        # Get highest severity from violations
        severity_order = {
            Severity.NONE: 0,
            Severity.LOW: 1,
            Severity.MEDIUM: 2,
            Severity.HIGH: 3,
            Severity.CRITICAL: 4
        }
        
        max_severity = max(
            (severity_order[v.severity] for v in state['violations']),
            default=0
        )
        
        # Convert back to Severity enum
        for sev, order in severity_order.items():
            if order == max_severity:
                state['severity'] = sev
                break
        
        logger.info(f"Calculated severity: {state['severity']}")
        return state
    
    def make_decision(self, state: ModerationState) -> ModerationState:
        """
        Make final moderation decision based on all checks.
        """
        logger.info(f"Making decision for: {state['content_id']}")
        state['processing_steps'].append('decision')
        state['timestamps']['decision'] = datetime.utcnow().isoformat()
        
        # If there was an error in validation, decision is already set
        if state.get('error') and state.get('decision'):
            return state
        
        violations = state['violations']
        severity = state['severity']
        
        # Calculate overall confidence
        if violations:
            state['confidence'] = sum(v.confidence for v in violations) / len(violations)
        else:
            state['confidence'] = 0.95  # High confidence in clean content
        
        # Decision logic
        if not violations:
            # No violations - approve
            state['decision'] = Decision.APPROVE
            state['reasoning'] = "Content passed all moderation checks with no violations detected"
            state['recommended_action'] = "Publish content"
            state['requires_human_review'] = False
            state['escalate'] = False
            state['allow_appeals'] = False
            
        elif severity == Severity.CRITICAL:
            # Critical severity - reject and escalate
            state['decision'] = Decision.ESCALATE
            state['reasoning'] = self._build_reasoning(violations)
            state['recommended_action'] = "Immediate removal required, escalate to senior moderator"
            state['requires_human_review'] = True
            state['escalate'] = True
            state['allow_appeals'] = True
            
        elif severity == Severity.HIGH:
            # High severity - reject
            state['decision'] = Decision.REJECT
            state['reasoning'] = self._build_reasoning(violations)
            state['recommended_action'] = "Remove content and warn user"
            state['requires_human_review'] = False
            state['escalate'] = False
            state['allow_appeals'] = True
            
        elif severity == Severity.MEDIUM:
            # Medium severity - flag for review
            state['decision'] = Decision.FLAG
            state['reasoning'] = self._build_reasoning(violations)
            state['recommended_action'] = "Hold for human review before publishing"
            state['requires_human_review'] = True
            state['escalate'] = False
            state['allow_appeals'] = True
            
        elif severity == Severity.LOW:
            # Low severity - flag but may auto-approve based on confidence
            auto_approve_threshold = self.config.get('auto_approve_confidence', 0.9)
            
            if state['confidence'] < 0.7:  # Low confidence, needs review
                state['decision'] = Decision.FLAG
                state['reasoning'] = self._build_reasoning(violations)
                state['recommended_action'] = "Review recommended due to low confidence"
                state['requires_human_review'] = True
            else:
                # Minor issues, can approve with warning
                state['decision'] = Decision.APPROVE
                state['reasoning'] = f"Minor violations detected but within acceptable thresholds: {self._build_reasoning(violations)}"
                state['recommended_action'] = "Approve with content warning or filter"
                state['requires_human_review'] = False
            
            state['escalate'] = False
            state['allow_appeals'] = True
        
        logger.info(f"Decision: {state['decision']}, Severity: {state['severity']}, Confidence: {state['confidence']:.2f}")
        return state
    
    def _build_reasoning(self, violations: List[Violation]) -> str:
        """Build human-readable reasoning from violations."""
        if not violations:
            return "No violations detected"
        
        # Group violations by type
        violation_groups = {}
        for v in violations:
            v_type = v.violation_type.value
            if v_type not in violation_groups:
                violation_groups[v_type] = []
            violation_groups[v_type].append(v)
        
        # Build reasoning
        parts = []
        for v_type, v_list in violation_groups.items():
            count = len(v_list)
            avg_conf = sum(v.confidence for v in v_list) / count
            parts.append(f"{v_type} (confidence: {avg_conf:.2f})")
        
        reasoning = f"Detected violations: {', '.join(parts)}"
        
        # Add details from highest confidence violation
        highest_violation = max(violations, key=lambda v: v.confidence)
        if highest_violation.details:
            reasoning += f". Primary concern: {highest_violation.details}"
        
        return reasoning
