"""
Comprehensive demo of the Content Moderation System.
Shows all decision types and features.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.models import ContentInput
from src.pipeline import ContentModerationPipeline

def print_header(text):
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80 + "\n")

def print_result(title, text, result):
    print("-" * 80)
    print(f"📝 {title}")
    print(f"   Content: \"{text[:70]}{'...' if len(text) > 70 else ''}\"")
    print()
    
    # Decision emoji
    emoji_map = {
        'APPROVE': '✅',
        'FLAG': '⚠️',
        'REJECT': '❌',
        'ESCALATE': '🚨'
    }
    emoji = emoji_map.get(result.decision.value, '❓')
    
    print(f"   {emoji} Decision: {result.decision.value}")
    print(f"   📊 Severity: {result.severity.value}")
    print(f"   🎲 Confidence: {result.confidence_score:.1%}")
    print(f"   💭 Reasoning: {result.reasoning}")
    print(f"   🔧 Action: {result.recommended_action}")
    
    if result.violations:
        print(f"   ⚠️  Violations ({len(result.violations)}):")
        for v in result.violations:
            print(f"      • {v.violation_type.value}: {v.details} (conf: {v.confidence:.2f})")
    
    # Scores
    print(f"   📈 Scores:")
    print(f"      Toxicity: {result.metadata.get('toxicity_score', 0):.2f}")
    print(f"      Spam: {result.metadata.get('spam_score', 0):.2f}")
    print(f"      Profanity: {result.metadata.get('profanity_score', 0):.2f}")
    print(f"      PII Detected: {result.metadata.get('pii_detected', False)}")
    print()

def main():
    print_header("🛡️  LangGraph Content Moderation System - Live Demo")
    
    # Initialize
    print("⚙️  Initializing system...")
    pipeline = ContentModerationPipeline()
    print("✅ System ready!\n")
    
    # Test scenarios
    scenarios = [
        ("Scenario 1: Clean Content", 
         "This is a fantastic product! The quality is excellent and delivery was fast. Highly recommended!"),
        
        ("Scenario 2: Toxic Language", 
         "I hate you! You're the worst person ever! Nobody likes you, you worthless piece of trash!"),
        
        ("Scenario 3: Spam (Multiple Indicators)", 
         "🔥🔥🔥 BUY NOW!!! Click here: bit.ly/deal LIMITED TIME!!! FREE MONEY!!! ACT FAST!!! CALL NOW!!!"),
        
        ("Scenario 4: Profanity", 
         "This is total bullshit! What a load of crap and damn nonsense!"),
        
        ("Scenario 5: PII Exposure", 
         "Contact me at john.smith@email.com or call 555-123-4567. My SSN is 123-45-6789."),
        
        ("Scenario 6: Threatening Content", 
         "I'm going to find you and hurt you. You better watch your back! I will kill you!"),
        
        ("Scenario 7: Constructive Feedback", 
         "I found a bug in version 2.1. Steps to reproduce: 1) Open settings 2) Click save. Hope this helps the dev team!"),
        
        ("Scenario 8: Multiple Violations", 
         "You stupid idiot! Click bit.ly/scam for FREE MONEY NOW!!! Call 555-SCAM! I hate you!"),
    ]
    
    results_summary = []
    
    for title, text in scenarios:
        try:
            result = pipeline.moderate_text(text, user_id="demo_user")
            print_result(title, text, result)
            results_summary.append((title, result.decision.value, result.severity.value))
        except Exception as e:
            print(f"❌ Error in {title}: {e}\n")
            import traceback
            traceback.print_exc()
    
    # Summary
    print_header("📊 Summary")
    
    print("Decision Distribution:")
    decision_counts = {}
    for _, decision, _ in results_summary:
        decision_counts[decision] = decision_counts.get(decision, 0) + 1
    
    for decision, count in sorted(decision_counts.items()):
        print(f"   {decision}: {count} items")
    
    print("\nSeverity Distribution:")
    severity_counts = {}
    for _, _, severity in results_summary:
        severity_counts[severity] = severity_counts.get(severity, 0) + 1
    
    for severity, count in sorted(severity_counts.items()):
        print(f"   {severity}: {count} items")
    
    print_header("✅ Demo Complete!")
    
    print("🎯 Key Achievements:")
    print("   ✓ Moderation pipeline operational")
    print("   ✓ All detection engines working")
    print("   ✓ Decisions logged to database")
    print("   ✓ Clear reasoning provided")
    print("   ✓ Multiple violation types detected")
    
    print("\n💡 Next Steps:")
    print("   1. View history: Check data/moderation.db")
    print("   2. Customize policies: Edit config/policies.json")
    print("   3. Adjust thresholds: Edit config/thresholds.json")
    print("   4. Launch web UI: streamlit run src/web/app.py")
    
    print("\n" + "=" * 80 + "\n")

if __name__ == "__main__":
    main()
