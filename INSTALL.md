# 🛡️ LangGraph Content Moderation System

## Installation & Setup Guide

This guide will help you set up and run the Content Moderation System.

---

## 📋 Prerequisites

- **Python 3.8+** (Check: `python --version`)
- **pip** (Python package manager)
- **10-15 minutes** of setup time

---

## 🚀 Quick Setup (Automated)

### Option 1: One-Command Setup

```bash
cd "LangGraph Content Moderation System"
python setup.py
```

This automated script will:

- ✅ Check Python version
- ✅ Create necessary directories
- ✅ Install all dependencies
- ✅ Set up environment variables
- ✅ Initialize the database
- ✅ Run tests to verify installation

---

## 🔧 Manual Setup (Step-by-Step)

### Step 1: Navigate to Project Directory

```bash
cd "LangGraph Content Moderation System"
```

### Step 2: Create Virtual Environment (Recommended)

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Note:** Some optional dependencies (detoxify, better-profanity) may have compatibility issues. The system will work with rule-based alternatives if these fail.

### Step 4: Setup Environment Variables

```bash
copy .env.example .env
```

Edit `.env` file:

```bash
# Option 1: Use free alternatives (default, no API key needed)
USE_FREE_ALTERNATIVES=true

# Option 2: Use OpenAI (optional, requires API key)
USE_OPENAI=false
OPENAI_API_KEY=your-key-here

# Option 3: Use Anthropic (optional, requires API key)
USE_ANTHROPIC=false
ANTHROPIC_API_KEY=your-key-here
```

### Step 5: Initialize Database

```bash
python src/db/init_db.py
```

Expected output:

```
Database initialized successfully!
```

### Step 6: Verify Installation

```bash
python tests/test_pipeline.py
```

---

## ✅ Verify Installation

Test that everything works:

```bash
# Test 1: Simple moderation
python src/cli.py moderate "This is a great product!"

# Expected: ✅ APPROVE

# Test 2: Toxic content
python src/cli.py moderate "I hate you! You're stupid!"

# Expected: ❌ REJECT

# Test 3: Run demo
python examples/demo_moderation.py
```

---

## 🎯 Usage Examples

### 1. Command Line Interface

```bash
# Moderate single text
python src/cli.py moderate "Your text here"

# Moderate from file
python src/cli.py moderate-file samples/test_content.txt

# Batch processing
python src/cli.py batch samples/batch_content.json

# View history
python src/cli.py history --limit 10

# Get specific decision
python src/cli.py get mod_abc123

# Submit appeal
python src/cli.py appeal mod_abc123 "This was a mistake"
```

### 2. Python API

```python
from src.models import ContentInput
from src.pipeline import ContentModerationPipeline

# Initialize pipeline
pipeline = ContentModerationPipeline()

# Moderate content
result = pipeline.moderate_text(
    text="This is a test comment",
    user_id="user_123"
)

# Check result
print(f"Decision: {result.decision}")
print(f"Confidence: {result.confidence_score}")
print(f"Reasoning: {result.reasoning}")

# Check for violations
if result.violations:
    for v in result.violations:
        print(f"- {v.violation_type}: {v.details}")
```

### 3. Web Interface

```bash
streamlit run src/web/app.py
```

Then open: http://localhost:8501

---

## 📁 Project Structure

```
LangGraph Content Moderation System/
├── src/
│   ├── models/              # Data models
│   ├── engines/             # Moderation engines
│   ├── graph/               # LangGraph workflow
│   ├── db/                  # Database & logging
│   ├── web/                 # Streamlit interface
│   ├── pipeline.py          # Main pipeline
│   └── cli.py               # CLI interface
├── config/
│   ├── policies.json        # Policy configuration
│   └── thresholds.json      # Threshold settings
├── samples/                 # Sample content & examples
├── tests/                   # Test suite
├── examples/                # Usage examples
├── data/                    # SQLite database (created on init)
├── logs/                    # Log files (created on init)
├── README.md                # Full documentation
├── QUICKSTART.md            # Quick start guide
├── INSTALL.md               # This file
└── setup.py                 # Automated setup script
```

---

## 🔧 Configuration

### Customize Policies

Edit `config/policies.json`:

```json
{
  "toxicity": {
    "enabled": true,
    "threshold": 0.7,
    "auto_reject_threshold": 0.9
  },
  "spam": {
    "enabled": true,
    "max_urls": 3,
    "spam_patterns": ["buy now", "click here"]
  }
}
```

### Adjust Thresholds

Edit `config/thresholds.json`:

```json
{
  "toxicity_threshold": 0.7,
  "spam_threshold": 0.6,
  "auto_approve_confidence": 0.9
}
```

---

## 🐛 Troubleshooting

### Issue: Import errors for detoxify or better-profanity

**Solution:** These are optional. The system falls back to rule-based detection.

```bash
# To use ML-based detection, install separately:
pip install detoxify torch
pip install better-profanity
```

### Issue: Database errors

**Solution:** Re-initialize the database:

```bash
python src/db/init_db.py
```

### Issue: "No module named 'src'"

**Solution:** Make sure you're in the project root directory:

```bash
cd "LangGraph Content Moderation System"
```

### Issue: LangGraph import errors

**Solution:** Install langgraph:

```bash
pip install langgraph langchain langchain-core
```

### Issue: Streamlit not found

**Solution:** Install streamlit:

```bash
pip install streamlit
```

---

## 📊 Performance Notes

### System Requirements

- **CPU:** Any modern processor
- **RAM:** 2GB minimum, 4GB recommended
- **Storage:** 500MB for installation + database
- **Network:** Optional (only if using API-based detection)

### Processing Speed

- **Rule-based (free):** 50-100ms per item
- **ML-based (with detoxify):** 200-500ms per item
- **Batch processing:** ~100 items per minute

---

## 🔐 Security Notes

### API Keys

- Store API keys in `.env` file (never commit to git)
- `.env` is already in `.gitignore`
- Use environment variables for production

### Database

- SQLite database stores moderation history
- Located in `data/moderation.db`
- Contains sensitive content - protect accordingly
- Regular backups recommended for production

### Content Privacy

- System logs all moderated content
- Implement data retention policies
- Consider GDPR/privacy requirements
- Audit logs contain full text of moderated content

---

## 🚀 Next Steps

1. ✅ **Test the system** with sample content
2. ✅ **Customize policies** in `config/policies.json`
3. ✅ **Integrate into your app** using Python API
4. ✅ **Set up monitoring** via web interface
5. ✅ **Review decisions** regularly via CLI history

---

## 📚 Additional Resources

- **Full Documentation:** `README.md`
- **Quick Start:** `QUICKSTART.md`
- **Decision Examples:** `samples/decision_examples.md`
- **Demo Script:** `examples/demo_moderation.py`
- **Test Suite:** `tests/test_pipeline.py`

---

## 💬 Support

For issues or questions:

1. Check this installation guide
2. Review `README.md`
3. Run demo: `python examples/demo_moderation.py`
4. Check CLI help: `python src/cli.py --help`

---

## ✨ Success Checklist

- [ ] Python 3.8+ installed
- [ ] Virtual environment created (recommended)
- [ ] Dependencies installed
- [ ] Environment configured (`.env` file)
- [ ] Database initialized
- [ ] Tests passing
- [ ] CLI working: `python src/cli.py moderate "test"`
- [ ] Demo running: `python examples/demo_moderation.py`

**Once all items are checked, you're ready to go!** 🎉

---

_Last updated: November 2025_
