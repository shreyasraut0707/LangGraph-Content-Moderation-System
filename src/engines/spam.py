"""
Spam detection engine.
"""
import re
import logging
from typing import List, Dict, Any
from urllib.parse import urlparse
from src.models import Violation, ViolationType, Severity

logger = logging.getLogger(__name__)


class SpamDetector:
    """Detects spam content including promotional spam and manipulation."""
    
    def __init__(self, threshold: float = 0.6, spam_patterns: List[str] = None):
        self.threshold = threshold
        self.spam_patterns = spam_patterns or self._default_spam_patterns()
        
    def _default_spam_patterns(self) -> List[str]:
        """Default spam pattern indicators."""
        return [
            r'\b(buy now|order now|purchase now)\b',
            r'\bclick here\b',
            r'\b(limited offer|limited time)\b',
            r'\bact now\b',
            r'\b(free money|easy money|make money fast)\b',
            r'\b(work from home|earn from home)\b',
            r'\b(lose weight fast|miracle cure)\b',
            r'\bcongratulations!?\s+you\'?ve\s+won\b',
            r'\bclaim your prize\b',
            r'\b(100% free|totally free|absolutely free)\b',
            r'\b(no credit card|no payment)\b',
            r'\b(earn \$\$|make \$\$)\b',
        ]
    
    def detect(self, text: str, metadata: Dict[str, Any] = None) -> List[Violation]:
        """
        Detect spam in text.
        
        Args:
            text: The text to analyze
            metadata: Optional metadata about the content
            
        Returns:
            List of detected violations
        """
        violations = []
        spam_score = 0.0
        spam_indicators = []
        
        # Check for spam patterns
        pattern_score, pattern_matches = self._check_spam_patterns(text)
        spam_score += pattern_score
        spam_indicators.extend(pattern_matches)
        
        # Check for excessive URLs
        url_score, url_violations = self._check_urls(text)
        spam_score += url_score
        spam_indicators.extend(url_violations)
        
        # Check for excessive emojis
        emoji_score, emoji_info = self._check_emojis(text)
        spam_score += emoji_score
        if emoji_info:
            spam_indicators.append(emoji_info)
        
        # Check for excessive capitalization
        caps_score, caps_info = self._check_capitalization(text)
        spam_score += caps_score
        if caps_info:
            spam_indicators.append(caps_info)
        
        # Check for character repetition
        rep_score, rep_info = self._check_repetition(text)
        spam_score += rep_score
        if rep_info:
            spam_indicators.append(rep_info)
        
        # Normalize spam score (0-1)
        spam_score = min(spam_score / 5.0, 1.0)
        
        if spam_score >= self.threshold:
            severity = self._calculate_severity(spam_score)
            
            violation = Violation(
                violation_type=ViolationType.SPAM,
                confidence=spam_score,
                severity=severity,
                details=f"Detected spam with {len(spam_indicators)} indicators",
                evidence=spam_indicators[:5]  # Top 5 indicators
            )
            violations.append(violation)
        
        return violations
    
    def _check_spam_patterns(self, text: str) -> tuple[float, List[str]]:
        """Check for known spam patterns."""
        text_lower = text.lower()
        matches = []
        
        for pattern in self.spam_patterns:
            if re.search(pattern, text_lower):
                matches.append(f"Spam pattern: {pattern}")
        
        # Score based on number of matches
        score = min(len(matches) * 0.3, 1.0)
        return score, matches
    
    def _check_urls(self, text: str, max_urls: int = 3) -> tuple[float, List[str]]:
        """Check for excessive or suspicious URLs."""
        # Find all URLs
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        urls = re.findall(url_pattern, text)
        
        violations = []
        score = 0.0
        
        # Too many URLs
        if len(urls) > max_urls:
            score += 0.5
            violations.append(f"Excessive URLs: {len(urls)} found (max: {max_urls})")
        
        # Check for URL shorteners
        suspicious_domains = ['bit.ly', 'tinyurl.com', 'goo.gl', 'ow.ly', 't.co']
        for url in urls:
            parsed = urlparse(url)
            if any(domain in parsed.netloc for domain in suspicious_domains):
                score += 0.3
                violations.append(f"Suspicious shortened URL: {url}")
                break
        
        return score, violations
    
    def _check_emojis(self, text: str, max_emojis: int = 10) -> tuple[float, str]:
        """Check for excessive emoji usage."""
        # Simple emoji detection (Unicode ranges)
        emoji_pattern = r'[\U0001F300-\U0001F9FF]|[\U00002600-\U000027BF]'
        emojis = re.findall(emoji_pattern, text)
        
        if len(emojis) > max_emojis:
            score = min(len(emojis) / 20.0, 0.5)
            info = f"Excessive emojis: {len(emojis)} found"
            return score, info
        
        return 0.0, ""
    
    def _check_capitalization(self, text: str, max_ratio: float = 0.5) -> tuple[float, str]:
        """Check for excessive capitalization."""
        # Remove spaces and special characters
        letters = [c for c in text if c.isalpha()]
        
        if not letters:
            return 0.0, ""
        
        caps_count = sum(1 for c in letters if c.isupper())
        caps_ratio = caps_count / len(letters)
        
        if caps_ratio > max_ratio and len(letters) > 10:
            score = min(caps_ratio - max_ratio, 0.5)
            info = f"Excessive capitalization: {caps_ratio:.1%} of text"
            return score, info
        
        return 0.0, ""
    
    def _check_repetition(self, text: str, max_repetition: int = 3) -> tuple[float, str]:
        """Check for excessive character repetition."""
        # Find repeated characters (e.g., "!!!" or "???")
        repetition_pattern = r'(.)\1{' + str(max_repetition) + r',}'
        matches = re.findall(repetition_pattern, text)
        
        if matches:
            score = min(len(matches) * 0.2, 0.5)
            info = f"Excessive character repetition detected"
            return score, info
        
        # Find repeated words
        words = text.lower().split()
        word_counts = {}
        for word in words:
            if len(word) > 3:  # Only count words longer than 3 chars
                word_counts[word] = word_counts.get(word, 0) + 1
        
        max_word_repeat = max(word_counts.values()) if word_counts else 0
        if max_word_repeat > max_repetition:
            score = min((max_word_repeat - max_repetition) * 0.15, 0.3)
            info = f"Word repetition detected"
            return score, info
        
        return 0.0, ""
    
    def _calculate_severity(self, score: float) -> Severity:
        """Calculate severity based on spam score."""
        if score >= 0.9:
            return Severity.HIGH
        elif score >= 0.75:
            return Severity.MEDIUM
        elif score >= 0.6:
            return Severity.LOW
        else:
            return Severity.NONE
    
    def get_spam_score(self, text: str) -> float:
        """Get overall spam score for text."""
        violations = self.detect(text)
        if not violations:
            return 0.0
        return violations[0].confidence
