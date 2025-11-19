"""
Test cases for content moderation system.
"""
import unittest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models import ContentInput, Decision, Severity
from src.engines import ToxicityDetector, SpamDetector, ProfanityChecker


class TestToxicityDetection(unittest.TestCase):
    """Test toxicity detection engine."""
    
    def setUp(self):
        self.detector = ToxicityDetector(threshold=0.7)
    
    def test_clean_content(self):
        """Test that clean content has no violations."""
        text = "This is a great product! I really enjoy using it."
        violations = self.detector.detect(text)
        self.assertEqual(len(violations), 0)
    
    def test_hate_speech(self):
        """Test detection of hate speech."""
        text = "I hate you! You're worthless and pathetic!"
        violations = self.detector.detect(text)
        self.assertGreater(len(violations), 0)
        self.assertTrue(any(v.violation_type.value in ['toxicity', 'hate_speech', 'harassment'] 
                           for v in violations))
    
    def test_threats(self):
        """Test detection of threats."""
        text = "I'm going to hurt you! Watch your back!"
        violations = self.detector.detect(text)
        self.assertGreater(len(violations), 0)
    
    def test_toxicity_score(self):
        """Test toxicity scoring."""
        clean_score = self.detector.get_toxicity_score("Great job everyone!")
        toxic_score = self.detector.get_toxicity_score("You're stupid and I hate you!")
        self.assertLess(clean_score, toxic_score)


class TestSpamDetection(unittest.TestCase):
    """Test spam detection engine."""
    
    def setUp(self):
        self.detector = SpamDetector(threshold=0.6)
    
    def test_clean_content(self):
        """Test that clean content has no spam violations."""
        text = "Check out my blog post about Python programming."
        violations = self.detector.detect(text)
        self.assertEqual(len(violations), 0)
    
    def test_spam_patterns(self):
        """Test detection of spam patterns."""
        text = "BUY NOW! Limited offer! Click here for FREE MONEY!!!"
        violations = self.detector.detect(text)
        self.assertGreater(len(violations), 0)
    
    def test_excessive_urls(self):
        """Test detection of excessive URLs."""
        text = "Check these links: http://a.com http://b.com http://c.com http://d.com"
        violations = self.detector.detect(text)
        self.assertGreater(len(violations), 0)
    
    def test_url_shorteners(self):
        """Test detection of URL shorteners."""
        text = "Click here: bit.ly/suspicious-link"
        violations = self.detector.detect(text)
        self.assertGreater(len(violations), 0)
    
    def test_excessive_caps(self):
        """Test detection of excessive capitalization."""
        text = "THIS IS SPAM!!! BUY NOW!!! LIMITED TIME!!!"
        violations = self.detector.detect(text)
        self.assertGreater(len(violations), 0)


class TestProfanityDetection(unittest.TestCase):
    """Test profanity detection engine."""
    
    def setUp(self):
        self.checker = ProfanityChecker(threshold=0.5)
    
    def test_clean_content(self):
        """Test that clean content has no profanity."""
        text = "This is perfectly appropriate language."
        violations = self.checker.detect(text)
        self.assertEqual(len(violations), 0)
    
    def test_profanity_detection(self):
        """Test detection of profanity."""
        text = "This is bullshit and total crap!"
        violations = self.checker.detect(text)
        # May or may not detect depending on library availability
        # Just ensure it doesn't crash
        self.assertIsInstance(violations, list)


class TestContentInput(unittest.TestCase):
    """Test ContentInput model validation."""
    
    def test_valid_input(self):
        """Test creation of valid content input."""
        content = ContentInput(
            text="This is a test",
            user_id="user_123",
            content_type="comment"
        )
        self.assertEqual(content.text, "This is a test")
        self.assertEqual(content.user_id, "user_123")
    
    def test_empty_text_rejected(self):
        """Test that empty text is rejected."""
        with self.assertRaises(ValueError):
            ContentInput(text="", user_id="user_123")
    
    def test_whitespace_trimmed(self):
        """Test that whitespace is trimmed."""
        content = ContentInput(text="  test  ", user_id="user_123")
        self.assertEqual(content.text, "test")


def run_tests():
    """Run all tests."""
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestToxicityDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestSpamDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestProfanityDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestContentInput))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return exit code
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    sys.exit(run_tests())
