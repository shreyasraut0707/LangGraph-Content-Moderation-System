"""
Toxicity detection engine.
"""
import re
import logging
from typing import List, Optional, Dict, Any
from src.models import Violation, ViolationType, Severity

logger = logging.getLogger(__name__)


class ToxicityDetector:
    """Detects toxic content including hate speech, harassment, and threats."""
    
    def __init__(self, threshold: float = 0.7):
        self.threshold = threshold
        self.model = None
        self._initialize_detector()
        
    def _initialize_detector(self):
        """Initialize the toxicity detection model."""
        try:
            # Try to use detoxify library
            from detoxify import Detoxify
            self.model = Detoxify('original')
            logger.info("Initialized Detoxify model for toxicity detection")
        except ImportError:
            logger.warning("Detoxify not available, using rule-based detection")
            self.model = None
    
    def detect(self, text: str) -> List[Violation]:
        """
        Detect toxicity in text.
        
        Args:
            text: The text to analyze
            
        Returns:
            List of detected violations
        """
        violations = []
        
        if self.model:
            # Use ML model
            violations.extend(self._detect_with_model(text))
        else:
            # Use rule-based detection
            violations.extend(self._detect_with_rules(text))
        
        return violations
    
    def _detect_with_model(self, text: str) -> List[Violation]:
        """Detect toxicity using ML model."""
        violations = []
        
        try:
            results = self.model.predict(text)
            
            # Check different toxicity categories
            categories = {
                'toxicity': ViolationType.TOXICITY,
                'severe_toxicity': ViolationType.TOXICITY,
                'obscene': ViolationType.PROFANITY,
                'threat': ViolationType.THREATS,
                'insult': ViolationType.HARASSMENT,
                'identity_attack': ViolationType.HATE_SPEECH
            }
            
            for category, violation_type in categories.items():
                if category in results:
                    score = results[category]
                    
                    if score >= self.threshold:
                        severity = self._calculate_severity(score)
                        
                        violation = Violation(
                            violation_type=violation_type,
                            confidence=float(score),
                            severity=severity,
                            details=f"Detected {category} with confidence {score:.2f}",
                            evidence=self._extract_evidence(text, category)
                        )
                        violations.append(violation)
            
        except Exception as e:
            logger.error(f"Error in model-based detection: {e}")
            # Fallback to rule-based
            violations.extend(self._detect_with_rules(text))
        
        return violations
    
    def _detect_with_rules(self, text: str) -> List[Violation]:
        """Detect toxicity using pattern matching rules."""
        violations = []
        text_lower = text.lower()
        
        # Hate speech patterns
        hate_patterns = [
            r'\b(hate|despise|detest)\s+(you|them|everyone)',
            r'\b(kill|murder|die)\s+(yourself|yourselves)',
            r'\b(worthless|pathetic|disgusting)\s+(person|people|human)',
            r'\b(racist|sexist|homophobic)\b',
        ]
        
        for pattern in hate_patterns:
            if re.search(pattern, text_lower):
                violations.append(Violation(
                    violation_type=ViolationType.HATE_SPEECH,
                    confidence=0.75,
                    severity=Severity.HIGH,
                    details="Detected hate speech patterns",
                    evidence=[pattern]
                ))
                break
        
        # Harassment patterns
        harassment_patterns = [
            r'\b(stupid|idiot|moron|dumb)\b',
            r'\byou\'re\s+(terrible|awful|horrible|worst)',
            r'\b(loser|failure|waste)\b',
        ]
        
        for pattern in harassment_patterns:
            if re.search(pattern, text_lower):
                violations.append(Violation(
                    violation_type=ViolationType.HARASSMENT,
                    confidence=0.70,
                    severity=Severity.MEDIUM,
                    details="Detected harassment or personal attacks",
                    evidence=[pattern]
                ))
                break
        
        # Threat patterns
        threat_patterns = [
            r'\b(will|gonna|going to)\s+(kill|hurt|harm|attack)',
            r'\b(threat|threaten|threatening)\b',
            r'\bwatch\s+your\s+back\b',
        ]
        
        for pattern in threat_patterns:
            if re.search(pattern, text_lower):
                violations.append(Violation(
                    violation_type=ViolationType.THREATS,
                    confidence=0.85,
                    severity=Severity.CRITICAL,
                    details="Detected threatening language",
                    evidence=[pattern]
                ))
                break
        
        return violations
    
    def _calculate_severity(self, score: float) -> Severity:
        """Calculate severity based on confidence score."""
        if score >= 0.95:
            return Severity.CRITICAL
        elif score >= 0.85:
            return Severity.HIGH
        elif score >= 0.7:
            return Severity.MEDIUM
        elif score >= 0.5:
            return Severity.LOW
        else:
            return Severity.NONE
    
    def _extract_evidence(self, text: str, category: str) -> List[str]:
        """Extract specific text excerpts as evidence."""
        # Simple word extraction for evidence
        words = text.split()
        evidence = []
        
        # Take first few words that might be problematic
        toxic_indicators = [
            'hate', 'kill', 'die', 'stupid', 'idiot', 'worst',
            'terrible', 'awful', 'disgusting', 'pathetic'
        ]
        
        for word in words:
            if word.lower() in toxic_indicators:
                # Get context around the word
                idx = words.index(word)
                start = max(0, idx - 2)
                end = min(len(words), idx + 3)
                evidence.append(' '.join(words[start:end]))
                if len(evidence) >= 3:
                    break
        
        return evidence[:3]  # Return up to 3 evidence snippets
    
    def get_toxicity_score(self, text: str) -> float:
        """Get overall toxicity score for text."""
        violations = self.detect(text)
        if not violations:
            return 0.0
        
        # Return highest confidence score
        return max(v.confidence for v in violations)
