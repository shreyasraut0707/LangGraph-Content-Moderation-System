"""
Profanity and content policy checker.
"""
import re
import logging
from typing import List, Set, Optional
from src.models import Violation, ViolationType, Severity

logger = logging.getLogger(__name__)


class ProfanityChecker:
    """Detects profanity and inappropriate language."""
    
    def __init__(self, threshold: float = 0.5, allow_mild: bool = False):
        self.threshold = threshold
        self.allow_mild = allow_mild
        self.profanity_checker = None
        self._initialize_checker()
        
        # Backup profanity list (mild)
        self.profanity_words = self._load_profanity_list()
        
    def _initialize_checker(self):
        """Initialize profanity detection library."""
        try:
            from better_profanity import profanity
            profanity.load_censor_words()
            self.profanity_checker = profanity
            logger.info("Initialized better-profanity checker")
        except ImportError:
            logger.warning("better-profanity not available, using basic word list")
            self.profanity_checker = None
    
    def _load_profanity_list(self) -> Set[str]:
        """Load basic profanity word list."""
        # Basic list (can be extended)
        return {
            'damn', 'hell', 'crap', 'ass', 'bastard',
            'bitch', 'shit', 'fuck', 'dick', 'cock',
            'pussy', 'slut', 'whore', 'fag', 'nigger'
        }
    
    def detect(self, text: str) -> List[Violation]:
        """
        Detect profanity in text.
        
        Args:
            text: The text to analyze
            
        Returns:
            List of detected violations
        """
        violations = []
        
        if self.profanity_checker:
            has_profanity = self.profanity_checker.contains_profanity(text)
            if has_profanity:
                censored = self.profanity_checker.censor(text)
                profanity_count = censored.count('*')
                
                severity = Severity.MEDIUM if profanity_count < 5 else Severity.HIGH
                confidence = min(0.5 + (profanity_count * 0.1), 0.95)
                
                violation = Violation(
                    violation_type=ViolationType.PROFANITY,
                    confidence=confidence,
                    severity=severity,
                    details=f"Detected {profanity_count} profane words",
                    evidence=[censored[:100]]
                )
                violations.append(violation)
        else:
            # Use basic word list
            found_words = self._check_word_list(text)
            if found_words:
                severity = Severity.MEDIUM if len(found_words) < 3 else Severity.HIGH
                confidence = min(0.6 + (len(found_words) * 0.1), 0.9)
                
                violation = Violation(
                    violation_type=ViolationType.PROFANITY,
                    confidence=confidence,
                    severity=severity,
                    details=f"Detected {len(found_words)} profane words",
                    evidence=list(found_words)[:5]
                )
                violations.append(violation)
        
        return violations
    
    def _check_word_list(self, text: str) -> List[str]:
        """Check text against profanity word list."""
        text_lower = text.lower()
        words = re.findall(r'\b\w+\b', text_lower)
        found = []
        
        for word in words:
            if word in self.profanity_words:
                found.append(word)
        
        return found


class PIIDetector:
    """Detects Personal Identifiable Information."""
    
    def __init__(self):
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b(\+?1[-.]?)?\(?\d{3}\)?[-.]?\d{3}[-.]?\d{4}\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'ip_address': r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b',
        }
    
    def detect(self, text: str) -> List[Violation]:
        """
        Detect PII in text.
        
        Args:
            text: The text to analyze
            
        Returns:
            List of detected violations
        """
        violations = []
        detected_pii = []
        
        for pii_type, pattern in self.patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                detected_pii.append(f"{pii_type}: {len(matches)} found")
        
        if detected_pii:
            violation = Violation(
                violation_type=ViolationType.PII_EXPOSURE,
                confidence=0.9,
                severity=Severity.HIGH,
                details="Personal Identifiable Information detected",
                evidence=detected_pii
            )
            violations.append(violation)
        
        return violations


class PolicyChecker:
    """Checks content against custom policy rules."""
    
    def __init__(self, min_length: int = 1, max_length: int = 10000):
        self.min_length = min_length
        self.max_length = max_length
        
        # Prohibited topics/keywords
        self.prohibited_patterns = {
            'illegal_drugs': [
                r'\b(buy|sell|selling)\s+(cocaine|heroin|meth|weed|marijuana)\b',
                r'\b(drug dealer|drug dealing)\b'
            ],
            'weapons_sale': [
                r'\b(sell|selling|buy|buying)\s+(gun|guns|weapon|weapons|firearms?)\b',
                r'\b(illegal weapon|unregistered gun)\b'
            ],
            'adult_services': [
                r'\b(escort service|call girl|prostitution)\b',
                r'\b(sex for money|sexual services)\b'
            ],
            'gambling': [
                r'\b(online casino|betting site|gambling site)\b',
                r'\b(bet now|place your bet)\b'
            ]
        }
    
    def detect(self, text: str) -> List[Violation]:
        """
        Check text against policy rules.
        
        Args:
            text: The text to analyze
            
        Returns:
            List of detected violations
        """
        violations = []
        
        # Check length
        if len(text) < self.min_length:
            violation = Violation(
                violation_type=ViolationType.OTHER,
                confidence=1.0,
                severity=Severity.LOW,
                details=f"Content too short (min: {self.min_length} chars)",
                evidence=[]
            )
            violations.append(violation)
        
        if len(text) > self.max_length:
            violation = Violation(
                violation_type=ViolationType.OTHER,
                confidence=1.0,
                severity=Severity.MEDIUM,
                details=f"Content too long (max: {self.max_length} chars)",
                evidence=[]
            )
            violations.append(violation)
        
        # Check prohibited topics
        text_lower = text.lower()
        for topic, patterns in self.prohibited_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    violation = Violation(
                        violation_type=ViolationType.OTHER,
                        confidence=0.85,
                        severity=Severity.HIGH,
                        details=f"Prohibited topic detected: {topic}",
                        evidence=[pattern]
                    )
                    violations.append(violation)
                    break
        
        return violations
