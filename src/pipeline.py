"""
Main content moderation pipeline.
"""
import json
import logging
import os
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv

from src.models import ContentInput, ModerationResult
from src.graph import create_moderation_workflow
from src.db.audit_log import AuditLogger

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ContentModerationPipeline:
    """
    Main pipeline for content moderation.
    
    This pipeline orchestrates the entire moderation process:
    1. Load configuration
    2. Run content through LangGraph workflow
    3. Log decisions to audit trail
    """
    
    def __init__(self, config_path: Optional[str] = None, enable_logging: bool = True):
        """
        Initialize the moderation pipeline.
        
        Args:
            config_path: Path to configuration file (uses default if not provided)
            enable_logging: Whether to enable audit logging
        """
        self.config = self._load_config(config_path)
        self.workflow = create_moderation_workflow(self.config)
        self.enable_logging = enable_logging
        
        if self.enable_logging:
            self.audit_logger = AuditLogger()
        else:
            self.audit_logger = None
        
        logger.info("Content Moderation Pipeline initialized")
    
    def _load_config(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """Load configuration from file."""
        if config_path is None:
            # Use default config paths
            config_path = "config/thresholds.json"
        
        config_file = Path(config_path)
        
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                logger.info(f"Loaded configuration from {config_path}")
                return config
            except Exception as e:
                logger.warning(f"Error loading config: {e}. Using defaults.")
        
        # Default configuration
        return {
            'toxicity_threshold': float(os.getenv('TOXICITY_THRESHOLD', '0.7')),
            'spam_threshold': float(os.getenv('SPAM_THRESHOLD', '0.6')),
            'profanity_threshold': float(os.getenv('PROFANITY_THRESHOLD', '0.5')),
            'auto_approve_confidence': float(os.getenv('AUTO_APPROVE_CONFIDENCE', '0.9')),
        }
    
    def moderate(self, content: ContentInput) -> ModerationResult:
        """
        Moderate content through the pipeline.
        
        Args:
            content: ContentInput to moderate
            
        Returns:
            ModerationResult with decision and reasoning
        """
        logger.info(f"Moderating content from user: {content.user_id}")
        
        try:
            # Run through workflow
            result = self.workflow.moderate(content)
            
            # Log to audit trail
            if self.enable_logging and self.audit_logger:
                self.audit_logger.log_decision(result)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in moderation pipeline: {e}", exc_info=True)
            raise
    
    def moderate_text(
        self,
        text: str,
        user_id: Optional[str] = None,
        content_type: str = "comment"
    ) -> ModerationResult:
        """
        Convenience method to moderate plain text.
        
        Args:
            text: The text to moderate
            user_id: Optional user ID
            content_type: Type of content (comment, post, etc.)
            
        Returns:
            ModerationResult
        """
        content = ContentInput(
            text=text,
            content_type=content_type,
            user_id=user_id
        )
        return self.moderate(content)
    
    def moderate_batch(self, content_list: list[ContentInput]) -> list[ModerationResult]:
        """
        Moderate multiple content items.
        
        Args:
            content_list: List of ContentInput items
            
        Returns:
            List of ModerationResult
        """
        logger.info(f"Moderating batch of {len(content_list)} items")
        
        results = []
        for content in content_list:
            try:
                result = self.moderate(content)
                results.append(result)
            except Exception as e:
                logger.error(f"Error moderating item: {e}")
                # Continue with other items
        
        return results
    
    def get_decision(self, content_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve a previous moderation decision.
        
        Args:
            content_id: The content ID to look up
            
        Returns:
            Decision dict if found, None otherwise
        """
        if not self.audit_logger:
            logger.warning("Audit logging not enabled")
            return None
        
        return self.audit_logger.get_decision(content_id)
    
    def get_recent_decisions(self, limit: int = 10) -> list[Dict[str, Any]]:
        """
        Get recent moderation decisions.
        
        Args:
            limit: Maximum number of decisions to return
            
        Returns:
            List of decision dicts
        """
        if not self.audit_logger:
            logger.warning("Audit logging not enabled")
            return []
        
        return self.audit_logger.get_recent_decisions(limit)
    
    def close(self):
        """Clean up resources."""
        if self.audit_logger:
            self.audit_logger.close()


# Singleton instance for convenience
_pipeline_instance: Optional[ContentModerationPipeline] = None


def get_pipeline(force_new: bool = False) -> ContentModerationPipeline:
    """
    Get or create the global pipeline instance.
    
    Args:
        force_new: Force creation of new instance
        
    Returns:
        ContentModerationPipeline instance
    """
    global _pipeline_instance
    
    if _pipeline_instance is None or force_new:
        _pipeline_instance = ContentModerationPipeline()
    
    return _pipeline_instance
