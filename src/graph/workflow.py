"""
LangGraph workflow for content moderation.
"""
import uuid
import logging
from datetime import datetime
from typing import Dict, Any
try:
    from langgraph.graph import StateGraph, END
except ImportError:
    from langgraph.graph import Graph as StateGraph, END
from src.graph.state import ModerationState
from src.graph.nodes import ModerationNodes
from src.models import ContentInput, ModerationResult, Decision

logger = logging.getLogger(__name__)


class ModerationWorkflow:
    """
    LangGraph-based content moderation workflow.
    
    The workflow follows this sequence:
    1. Preprocess - Validate and prepare content
    2. Toxicity Check - Detect hate speech, harassment, threats
    3. Spam Check - Identify spam and manipulation
    4. Profanity Check - Detect inappropriate language
    5. PII Check - Find Personal Identifiable Information
    6. Policy Check - Verify general content policies
    7. Calculate Severity - Aggregate violation severity
    8. Make Decision - Final moderation decision
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the moderation workflow.
        
        Args:
            config: Configuration dictionary with thresholds and settings
        """
        self.config = config or {}
        self.nodes = ModerationNodes(config)
        self.graph = self._build_graph()
        
    def _build_graph(self):
        """Build the LangGraph workflow."""
        # Create the graph
        workflow = StateGraph(ModerationState)
        
        # Add nodes
        workflow.add_node("preprocess", self.nodes.preprocess)
        workflow.add_node("check_toxicity", self.nodes.check_toxicity)
        workflow.add_node("check_spam", self.nodes.check_spam)
        workflow.add_node("check_profanity", self.nodes.check_profanity)
        workflow.add_node("check_pii", self.nodes.check_pii)
        workflow.add_node("check_policy", self.nodes.check_policy)
        workflow.add_node("calculate_severity", self.nodes.calculate_severity)
        workflow.add_node("make_decision", self.nodes.make_decision)
        
        # Define the workflow edges (sequential processing)
        workflow.set_entry_point("preprocess")
        workflow.add_edge("preprocess", "check_toxicity")
        workflow.add_edge("check_toxicity", "check_spam")
        workflow.add_edge("check_spam", "check_profanity")
        workflow.add_edge("check_profanity", "check_pii")
        workflow.add_edge("check_pii", "check_policy")
        workflow.add_edge("check_policy", "calculate_severity")
        workflow.add_edge("calculate_severity", "make_decision")
        workflow.add_edge("make_decision", END)
        
        return workflow.compile()
    
    def moderate(self, content: ContentInput) -> ModerationResult:
        """
        Run content through the moderation workflow.
        
        Args:
            content: The content to moderate
            
        Returns:
            ModerationResult with decision and reasoning
        """
        # Generate unique content ID
        content_id = f"mod_{uuid.uuid4().hex[:12]}"
        
        logger.info(f"Starting moderation for content: {content_id}")
        
        # Initialize state
        initial_state: ModerationState = {
            'content': content,
            'content_id': content_id,
            'violations': [],
            'toxicity_score': 0.0,
            'spam_score': 0.0,
            'profanity_score': 0.0,
            'pii_detected': False,
            'decision': None,
            'severity': None,
            'confidence': 1.0,
            'reasoning': '',
            'recommended_action': '',
            'requires_human_review': False,
            'escalate': False,
            'allow_appeals': True,
            'processing_steps': [],
            'timestamps': {'start': datetime.utcnow().isoformat()},
            'error': None
        }
        
        # Run the workflow
        try:
            final_state = self.graph.invoke(initial_state)
            final_state['timestamps']['end'] = datetime.utcnow().isoformat()
            
            # Build result
            result = ModerationResult(
                content_id=content_id,
                decision=final_state['decision'],
                severity=final_state['severity'],
                violations=final_state['violations'],
                confidence_score=final_state['confidence'],
                reasoning=final_state['reasoning'],
                recommended_action=final_state['recommended_action'],
                appeals_allowed=final_state['allow_appeals'],
                review_required=final_state['requires_human_review'],
                original_text=content.text,
                content_type=content.content_type,
                user_id=content.user_id,
                metadata={
                    'processing_steps': final_state['processing_steps'],
                    'timestamps': final_state['timestamps'],
                    'toxicity_score': final_state['toxicity_score'],
                    'spam_score': final_state['spam_score'],
                    'profanity_score': final_state['profanity_score'],
                    'pii_detected': final_state['pii_detected'],
                    'escalate': final_state['escalate'],
                    'error': final_state.get('error')
                }
            )
            
            logger.info(f"Moderation complete: {content_id} - {result.decision.value}")
            return result
            
        except Exception as e:
            logger.error(f"Error in moderation workflow: {e}", exc_info=True)
            
            # Return error result
            return ModerationResult(
                content_id=content_id,
                decision=Decision.FLAG,
                severity=initial_state['severity'] or 'MEDIUM',
                violations=[],
                confidence_score=0.0,
                reasoning=f"Moderation workflow error: {str(e)}",
                recommended_action="Manual review required due to processing error",
                appeals_allowed=True,
                review_required=True,
                original_text=content.text,
                content_type=content.content_type,
                user_id=content.user_id,
                metadata={'error': str(e)}
            )


def create_moderation_workflow(config: Dict[str, Any] = None) -> ModerationWorkflow:
    """
    Factory function to create a moderation workflow.
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Configured ModerationWorkflow instance
    """
    return ModerationWorkflow(config)
