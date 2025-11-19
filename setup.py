"""
Setup script for easy installation and initialization.
"""
import os
import sys
import subprocess
from pathlib import Path


def print_header(text):
    """Print styled header."""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80 + "\n")


def run_command(command, description):
    """Run a command and report status."""
    print(f"⚙️  {description}...")
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        print(f"✅ {description} - Success!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - Failed!")
        print(f"Error: {e.stderr}")
        return False


def main():
    """Main setup function."""
    print_header("🛡️  LangGraph Content Moderation System - Setup")
    
    print("This script will set up your environment and install dependencies.\n")
    
    # Check Python version
    print("🐍 Checking Python version...")
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required!")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected\n")
    
    # Create directories
    print("📁 Creating directories...")
    directories = ['data', 'logs']
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"   Created: {directory}/")
    print("✅ Directories created\n")
    
    # Check for virtual environment
    if not hasattr(sys, 'real_prefix') and not (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix):
        print("⚠️  WARNING: Not running in a virtual environment!")
        print("   It's recommended to use a virtual environment.")
        response = input("   Continue anyway? (y/N): ")
        if response.lower() != 'y':
            print("\n💡 Create a virtual environment with:")
            print("   python -m venv venv")
            print("   venv\\Scripts\\activate  (Windows)")
            print("   source venv/bin/activate  (Mac/Linux)")
            sys.exit(0)
    
    # Install dependencies
    print_header("📦 Installing Dependencies")
    
    # Check if pip needs upgrade
    run_command(
        f"{sys.executable} -m pip install --upgrade pip",
        "Upgrading pip"
    )
    
    # Install requirements
    if not run_command(
        f"{sys.executable} -m pip install -r requirements.txt",
        "Installing requirements"
    ):
        print("\n❌ Failed to install some dependencies.")
        print("💡 You can try installing manually:")
        print("   pip install -r requirements.txt")
        response = input("\nContinue anyway? (y/N): ")
        if response.lower() != 'y':
            sys.exit(1)
    
    # Setup .env file
    print_header("⚙️  Configuring Environment")
    
    if not Path('.env').exists():
        print("📝 Creating .env file from template...")
        try:
            import shutil
            shutil.copy('.env.example', '.env')
            print("✅ Created .env file")
            print("💡 Edit .env to configure API keys (optional)")
        except Exception as e:
            print(f"⚠️  Could not create .env: {e}")
    else:
        print("✅ .env file already exists")
    
    # Initialize database
    print_header("🗄️  Initializing Database")
    
    if run_command(
        f"{sys.executable} src/db/init_db.py",
        "Creating database tables"
    ):
        print("✅ Database initialized successfully!")
    
    # Run tests
    print_header("🧪 Running Tests")
    
    response = input("Run tests to verify installation? (Y/n): ")
    if response.lower() != 'n':
        if run_command(
            f"{sys.executable} tests/test_pipeline.py",
            "Running test suite"
        ):
            print("✅ All tests passed!")
        else:
            print("⚠️  Some tests failed, but setup is complete.")
    
    # Success message
    print_header("✅ Setup Complete!")
    
    print("🎉 Your Content Moderation System is ready to use!\n")
    
    print("🚀 Quick Start:\n")
    print("1. Test the system:")
    print('   python src/cli.py moderate "This is a test comment"\n')
    
    print("2. Run the demo:")
    print("   python examples/demo_moderation.py\n")
    
    print("3. Process batch:")
    print("   python src/cli.py batch samples/batch_content.json\n")
    
    print("4. Launch web interface:")
    print("   streamlit run src/web/app.py\n")
    
    print("📚 Documentation:")
    print("   - README.md: Full documentation")
    print("   - QUICKSTART.md: Quick start guide")
    print("   - samples/decision_examples.md: Example decisions\n")
    
    print("💡 For help:")
    print("   python src/cli.py --help\n")
    
    print("=" * 80)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Setup failed with error: {e}")
        sys.exit(1)
