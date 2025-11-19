"""
Quick Start Guide for LangGraph Content Moderation System
"""

# Quick Start Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- 10 minutes

## Installation (5 minutes)

### Step 1: Navigate to Project Directory

```bash
cd "LangGraph Content Moderation System"
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Setup Environment

```bash
# Copy environment template
copy .env.example .env

# Edit .env if you want to use OpenAI/Anthropic (optional)
# Otherwise, it will use free alternatives
```

### Step 5: Initialize Database

```bash
python src/db/init_db.py
```

## Quick Test (2 minutes)

### Test 1: Moderate Single Text

```bash
python src/cli.py moderate "This is a great product!"
```

Expected output: ✅ APPROVE

### Test 2: Moderate Toxic Content

```bash
python src/cli.py moderate "I hate you! You're stupid!"
```

Expected output: ❌ REJECT

### Test 3: Run Demo

```bash
python examples/demo_moderation.py
```

This will show 8 different moderation scenarios.

## Using the System

### Command Line Interface

```bash
# Moderate text
python src/cli.py moderate "Your text here"

# Moderate from file
python src/cli.py moderate-file samples/test_content.txt

# Batch process
python src/cli.py batch samples/batch_content.json

# View history
python src/cli.py history

# Get specific decision
python src/cli.py get <content_id>

# Submit appeal
python src/cli.py appeal <decision_id> "Appeal reason"
```

### Python API

```python
from src.models import ContentInput
from src.pipeline import ContentModerationPipeline

# Initialize pipeline
pipeline = ContentModerationPipeline()

# Moderate content
result = pipeline.moderate_text(
    text="Your content here",
    user_id="user_123"
)

print(f"Decision: {result.decision}")
print(f"Confidence: {result.confidence_score}")
print(f"Reasoning: {result.reasoning}")
```

### Web Interface (Optional)

```bash
streamlit run src/web/app.py
```

Then open http://localhost:8501

## Testing

```bash
# Run tests
python tests/test_pipeline.py

# Run demo
python examples/demo_moderation.py
```

## Configuration

Edit `config/policies.json` to customize:

- Toxicity threshold
- Spam patterns
- Profanity settings
- PII detection
- Content policies

Edit `config/thresholds.json` to adjust:

- Confidence thresholds
- Severity levels
- Auto-approval settings

## Troubleshooting

### ImportError for detoxify/better-profanity

These are optional. The system will fall back to rule-based detection.

### Database errors

Run: `python src/db/init_db.py`

### API key errors

If using free alternatives (default), no API key needed.
Set `USE_FREE_ALTERNATIVES=true` in .env

## Next Steps

1. ✅ Test with your own content
2. ✅ Customize policies in `config/policies.json`
3. ✅ Integrate into your application
4. ✅ Monitor decisions via CLI history
5. ✅ Set up web interface for team

## Support

- Check `samples/decision_examples.md` for examples
- Review `README.md` for detailed documentation
- Run `python src/cli.py --help` for CLI usage

## Success Criteria

✅ System can moderate content
✅ Provides clear reasoning
✅ Logs decisions to database
✅ Supports appeals process
✅ Handles batch processing
✅ No API key required for basic usage

**You're ready to use the Content Moderation System!** 🎉
