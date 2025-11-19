"""
Command-line interface for content moderation.
"""
import click
import json
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

from src.models import ContentInput, AppealRequest
from src.pipeline import ContentModerationPipeline
from src.db.audit_log import AuditLogger


@click.group()
def cli():
    """LangGraph Content Moderation System CLI"""
    pass


@cli.command()
@click.argument('text')
@click.option('--user-id', default=None, help='User ID')
@click.option('--content-type', default='comment', help='Content type')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def moderate(text: str, user_id: Optional[str], content_type: str, verbose: bool):
    """Moderate a single piece of content."""
    click.echo("🛡️  Content Moderation System\n")
    
    try:
        # Initialize pipeline
        pipeline = ContentModerationPipeline()
        
        # Create content input
        content = ContentInput(
            text=text,
            user_id=user_id or "anonymous",
            content_type=content_type
        )
        
        click.echo(f"📝 Moderating content: \"{text[:100]}{'...' if len(text) > 100 else ''}\"\n")
        
        # Moderate
        result = pipeline.moderate(content)
        
        # Display result
        _display_result(result, verbose)
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--content-type', default='comment', help='Content type')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def moderate_file(file_path: str, content_type: str, verbose: bool):
    """Moderate content from a text file."""
    click.echo("🛡️  Content Moderation System - File Mode\n")
    
    try:
        # Read file
        with open(file_path, 'r', encoding='utf-8') as f:
            text = f.read().strip()
        
        if not text:
            click.echo("❌ File is empty", err=True)
            sys.exit(1)
        
        # Initialize pipeline
        pipeline = ContentModerationPipeline()
        
        # Create content input
        content = ContentInput(
            text=text,
            user_id="file_user",
            content_type=content_type
        )
        
        click.echo(f"📁 Moderating content from: {file_path}\n")
        
        # Moderate
        result = pipeline.moderate(content)
        
        # Display result
        _display_result(result, verbose)
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--output', '-o', type=click.Path(), help='Output file for results')
def batch(file_path: str, output: Optional[str]):
    """Moderate a batch of content from JSON file."""
    click.echo("🛡️  Content Moderation System - Batch Mode\n")
    
    try:
        # Read batch file
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            click.echo("❌ Batch file must contain a JSON array", err=True)
            sys.exit(1)
        
        # Initialize pipeline
        pipeline = ContentModerationPipeline()
        
        click.echo(f"📦 Processing {len(data)} items...\n")
        
        results = []
        
        with click.progressbar(data, label='Moderating content') as items:
            for item in items:
                content = ContentInput(**item)
                result = pipeline.moderate(content)
                results.append({
                    'content_id': result.content_id,
                    'decision': result.decision.value,
                    'severity': result.severity.value,
                    'confidence': result.confidence_score,
                    'reasoning': result.reasoning
                })
        
        # Display summary
        click.echo("\n\n📊 Batch Results Summary:")
        click.echo("=" * 50)
        
        decisions = {}
        for r in results:
            decisions[r['decision']] = decisions.get(r['decision'], 0) + 1
        
        for decision, count in decisions.items():
            click.echo(f"  {decision}: {count}")
        
        # Save results if output specified
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2)
            click.echo(f"\n💾 Results saved to: {output}")
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--limit', '-n', default=10, help='Number of recent decisions to show')
@click.option('--detailed', '-d', is_flag=True, help='Show detailed information')
def history(limit: int, detailed: bool):
    """Show recent moderation decisions."""
    click.echo("🛡️  Moderation History\n")
    
    try:
        audit_logger = AuditLogger()
        decisions = audit_logger.get_recent_decisions(limit)
        
        if not decisions:
            click.echo("No decisions found in history.")
            return
        
        click.echo(f"Last {len(decisions)} decisions:\n")
        click.echo("=" * 80)
        
        for i, decision in enumerate(decisions, 1):
            click.echo(f"\n{i}. Content ID: {decision['content_id']}")
            click.echo(f"   Decision: {_color_decision(decision['decision'])} | Severity: {decision['severity']}")
            click.echo(f"   Confidence: {decision['confidence_score']:.2f}")
            click.echo(f"   Time: {decision['created_at']}")
            
            if detailed and 'content_preview' in decision:
                click.echo(f"   Content: \"{decision['content_preview']}\"")
        
        audit_logger.close()
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('decision_id')
@click.argument('reason')
@click.option('--user-id', default='user', help='User ID submitting appeal')
def appeal(decision_id: str, reason: str, user_id: str):
    """Submit an appeal for a moderation decision."""
    click.echo("🛡️  Submit Appeal\n")
    
    try:
        # Create appeal request
        appeal_request = AppealRequest(
            decision_id=decision_id,
            user_id=user_id,
            reason=reason
        )
        
        # Log appeal
        audit_logger = AuditLogger()
        appeal_id = audit_logger.log_appeal(appeal_request)
        
        if appeal_id:
            click.echo(f"✅ Appeal submitted successfully!")
            click.echo(f"   Appeal ID: {appeal_id}")
            click.echo(f"   Decision ID: {decision_id}")
            click.echo(f"   Status: PENDING")
        else:
            click.echo("❌ Failed to submit appeal", err=True)
            sys.exit(1)
        
        audit_logger.close()
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        sys.exit(1)


@cli.command()
@click.argument('content_id')
def get(content_id: str):
    """Get details of a specific moderation decision."""
    click.echo("🛡️  Decision Details\n")
    
    try:
        audit_logger = AuditLogger()
        decision = audit_logger.get_decision(content_id)
        
        if not decision:
            click.echo(f"❌ Decision not found: {content_id}", err=True)
            sys.exit(1)
        
        click.echo(f"Content ID: {decision['content_id']}")
        click.echo(f"Decision: {_color_decision(decision['decision'])}")
        click.echo(f"Severity: {decision['severity']}")
        click.echo(f"Confidence: {decision['confidence_score']:.2f}")
        click.echo(f"\nReasoning:")
        click.echo(f"  {decision['reasoning']}")
        click.echo(f"\nRecommended Action:")
        click.echo(f"  {decision['recommended_action']}")
        click.echo(f"\nTime: {decision['created_at']}")
        
        if decision.get('violations'):
            click.echo(f"\nViolations ({len(decision['violations'])}):")
            for v in decision['violations']:
                click.echo(f"  - {v['violation_type']}: {v['details']} (confidence: {v['confidence']:.2f})")
        
        audit_logger.close()
        
    except Exception as e:
        click.echo(f"❌ Error: {str(e)}", err=True)
        sys.exit(1)


def _display_result(result, verbose: bool = False):
    """Display moderation result in a formatted way."""
    # Decision
    decision_emoji = {
        'APPROVE': '✅',
        'FLAG': '⚠️',
        'REJECT': '❌',
        'ESCALATE': '🚨'
    }
    
    emoji = decision_emoji.get(result.decision.value, '❓')
    
    click.echo(f"🎯 Decision: {emoji} {_color_decision(result.decision.value)}")
    click.echo(f"📊 Severity: {result.severity.value}")
    click.echo(f"🎲 Confidence: {result.confidence_score:.2%}")
    
    click.echo(f"\n💭 Reasoning:")
    click.echo(f"   {result.reasoning}")
    
    click.echo(f"\n🔧 Recommended Action:")
    click.echo(f"   {result.recommended_action}")
    
    if result.violations:
        click.echo(f"\n⚠️  Violations ({len(result.violations)}):")
        for v in result.violations:
            click.echo(f"   • {v.violation_type.value}: {v.details}")
            if verbose and v.evidence:
                click.echo(f"     Evidence: {', '.join(v.evidence[:3])}")
    
    if verbose:
        click.echo(f"\n📋 Metadata:")
        click.echo(f"   Content ID: {result.content_id}")
        click.echo(f"   Review Required: {result.review_required}")
        click.echo(f"   Appeals Allowed: {result.appeals_allowed}")
        click.echo(f"   Toxicity Score: {result.metadata.get('toxicity_score', 0):.2f}")
        click.echo(f"   Spam Score: {result.metadata.get('spam_score', 0):.2f}")
        click.echo(f"   Profanity Score: {result.metadata.get('profanity_score', 0):.2f}")
        click.echo(f"   PII Detected: {result.metadata.get('pii_detected', False)}")


def _color_decision(decision: str) -> str:
    """Add color to decision text."""
    colors = {
        'APPROVE': 'green',
        'FLAG': 'yellow',
        'REJECT': 'red',
        'ESCALATE': 'bright_red'
    }
    color = colors.get(decision, 'white')
    return click.style(decision, fg=color, bold=True)


if __name__ == '__main__':
    cli()
