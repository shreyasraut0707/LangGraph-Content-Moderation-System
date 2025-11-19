"""
Simple test script to verify the moderation system works.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.models import ContentInput
from src.pipeline import ContentModerationPipeline

print("=" * 80)
print("🛡️  Testing LangGraph Content Moderation System")
print("=" * 80)
print()

# Initialize pipeline
print("⚙️  Initializing moderation pipeline...")
pipeline = ContentModerationPipeline()
print("✅ Pipeline initialized!")
print()

# Test cases
test_cases = [
    ("Clean content", "This is a great product! I highly recommend it."),
    ("Toxic content", "I hate you! You're stupid and worthless!"),
    ("Spam content", "🔥 BUY NOW! Click here: bit.ly/xyz LIMITED OFFER!!!"),
]

for title, text in test_cases:
    print("-" * 80)
    print(f"📝 Test: {title}")
    print(f"   Content: \"{text[:60]}{'...' if len(text) > 60 else ''}\"")
    print()
    
    try:
        # Moderate
        result = pipeline.moderate_text(text, user_id="test_user")
        
        # Display result
        print(f"   ✅ Decision: {result.decision.value}")
        print(f"   📊 Severity: {result.severity.value}")
        print(f"   🎲 Confidence: {result.confidence_score:.1%}")
        print(f"   💭 Reasoning: {result.reasoning}")
        
        if result.violations:
            print(f"   ⚠️  Violations: {len(result.violations)}")
            for v in result.violations:
                print(f"      - {v.violation_type.value}: {v.details}")
        
        print()
        
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        print()

print("=" * 80)
print("✅ All tests completed!")
print("=" * 80)
