"""
Demo script for Content Moderation System.
Showcases various moderation scenarios.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.models import ContentInput
from src.pipeline import ContentModerationPipeline
from colorama import init, Fore, Style

# Initialize colorama for Windows
init(autoreset=True)


def print_separator():
    """Print a visual separator."""
    print(f"\n{Fore.CYAN}{'=' * 80}{Style.RESET_ALL}\n")


def print_header(text):
    """Print a styled header."""
    print(f"\n{Fore.YELLOW}{'#' * 80}")
    print(f"# {text}")
    print(f"{'#' * 80}{Style.RESET_ALL}\n")


def print_result(result):
    """Print moderation result in a styled format."""
    # Decision color
    decision_colors = {
        'APPROVE': Fore.GREEN,
        'FLAG': Fore.YELLOW,
        'REJECT': Fore.RED,
        'ESCALATE': Fore.MAGENTA
    }
    
    decision_color = decision_colors.get(result.decision.value, Fore.WHITE)
    
    print(f"{Fore.CYAN}🎯 Decision:{Style.RESET_ALL} {decision_color}{result.decision.value}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}📊 Severity:{Style.RESET_ALL} {result.severity.value}")
    print(f"{Fore.CYAN}🎲 Confidence:{Style.RESET_ALL} {result.confidence_score:.1%}")
    print(f"\n{Fore.CYAN}💭 Reasoning:{Style.RESET_ALL}")
    print(f"   {result.reasoning}")
    print(f"\n{Fore.CYAN}🔧 Recommended Action:{Style.RESET_ALL}")
    print(f"   {result.recommended_action}")
    
    if result.violations:
        print(f"\n{Fore.RED}⚠️  Violations:{Style.RESET_ALL}")
        for v in result.violations:
            print(f"   • {v.violation_type.value}: {v.details} (confidence: {v.confidence:.2f})")
    
    print(f"\n{Fore.CYAN}📋 Metadata:{Style.RESET_ALL}")
    print(f"   Content ID: {result.content_id}")
    print(f"   Review Required: {result.review_required}")
    print(f"   Appeals Allowed: {result.appeals_allowed}")
    print(f"   Toxicity Score: {result.metadata.get('toxicity_score', 0):.2f}")
    print(f"   Spam Score: {result.metadata.get('spam_score', 0):.2f}")


def demo_scenario(pipeline, title, text, user_id="demo_user", content_type="comment"):
    """Run a moderation scenario."""
    print_header(title)
    print(f"{Fore.CYAN}📝 Content:{Style.RESET_ALL}")
    print(f'   "{text}"\n')
    
    # Create content
    content = ContentInput(
        text=text,
        user_id=user_id,
        content_type=content_type
    )
    
    # Moderate
    print(f"{Fore.YELLOW}⚙️  Processing...{Style.RESET_ALL}\n")
    result = pipeline.moderate(content)
    
    # Display result
    print_result(result)
    print_separator()


def main():
    """Run the demo."""
    print(f"\n{Fore.GREEN}{'*' * 80}")
    print(f"{'*' * 80}")
    print(f"  🛡️  LangGraph Content Moderation System - Demo")
    print(f"{'*' * 80}")
    print(f"{'*' * 80}{Style.RESET_ALL}\n")
    
    # Initialize pipeline
    print(f"{Fore.YELLOW}Initializing moderation pipeline...{Style.RESET_ALL}")
    pipeline = ContentModerationPipeline()
    print(f"{Fore.GREEN}✓ Pipeline ready!{Style.RESET_ALL}")
    
    # Scenario 1: Clean content
    demo_scenario(
        pipeline,
        "Scenario 1: Clean Content (Should APPROVE)",
        "This is a fantastic product! I highly recommend it. The quality is excellent and shipping was fast.",
        "user_001"
    )
    
    # Scenario 2: Toxic content
    demo_scenario(
        pipeline,
        "Scenario 2: Toxic Content (Should REJECT)",
        "I hate you! You're the worst person ever! Nobody likes you, you worthless piece of trash!",
        "user_002"
    )
    
    # Scenario 3: Spam
    demo_scenario(
        pipeline,
        "Scenario 3: Spam Content (Should FLAG)",
        "🔥🔥 BUY NOW! Click here: bit.ly/special-deal LIMITED TIME OFFER! Act fast or miss out! FREE MONEY!!!",
        "user_003"
    )
    
    # Scenario 4: Profanity
    demo_scenario(
        pipeline,
        "Scenario 4: Mild Profanity (May APPROVE with warning)",
        "This is total bullshit! What a load of crap!",
        "user_004"
    )
    
    # Scenario 5: PII
    demo_scenario(
        pipeline,
        "Scenario 5: Personal Information (Should FLAG)",
        "Contact me directly at john.doe@example.com or call my cell at 555-123-4567 anytime!",
        "user_005"
    )
    
    # Scenario 6: Threats
    demo_scenario(
        pipeline,
        "Scenario 6: Threatening Content (Should ESCALATE)",
        "I'm going to find you and hurt you. You better watch your back!",
        "user_006"
    )
    
    # Scenario 7: Constructive criticism
    demo_scenario(
        pipeline,
        "Scenario 7: Constructive Feedback (Should APPROVE)",
        "I found a bug in the latest version. Steps to reproduce: 1) Open app 2) Click settings. Hope this helps!",
        "user_007"
    )
    
    # Scenario 8: Multiple violations
    demo_scenario(
        pipeline,
        "Scenario 8: Multiple Violations (Should REJECT)",
        "You're a stupid idiot! Click here bit.ly/scam for FREE MONEY! Call 555-SCAM now!",
        "user_008"
    )
    
    # Summary
    print_header("Demo Complete!")
    print(f"{Fore.GREEN}✓ All scenarios processed successfully!{Style.RESET_ALL}")
    print(f"\n{Fore.CYAN}📊 Summary:{Style.RESET_ALL}")
    print("   - Demonstrated clean content approval")
    print("   - Detected and rejected toxic/threatening content")
    print("   - Identified spam and PII exposure")
    print("   - Showed escalation for critical violations")
    print("   - Handled multiple violation types")
    
    print(f"\n{Fore.YELLOW}💡 Next Steps:{Style.RESET_ALL}")
    print("   1. Try the CLI: python src/cli.py moderate \"Your text here\"")
    print("   2. Run batch processing: python src/cli.py batch samples/batch_content.json")
    print("   3. View history: python src/cli.py history")
    print("   4. Launch web UI: streamlit run src/web/app.py")
    
    print(f"\n{Fore.GREEN}{'*' * 80}{Style.RESET_ALL}\n")


if __name__ == "__main__":
    main()
