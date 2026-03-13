"""
Setup validation and first-time setup helper script.
Run this after installation to verify everything is configured correctly.
"""

import sys
import os
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

def check_python_version():
    """Check Python version"""
    print("🔍 Checking Python version...")
    if sys.version_info < (3, 9):
        print("   ❌ Python 3.9 or higher required")
        print(f"   Current version: {sys.version}")
        return False
    print(f"   ✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    return True

def check_env_file():
    """Check if .env file exists"""
    print("\n🔍 Checking .env file...")
    env_path = Path(".env")
    if not env_path.exists():
        print("   ❌ .env file not found")
        print("   Creating .env from .env.example...")
        
        example_path = Path(".env.example")
        if example_path.exists():
            import shutil
            shutil.copy(example_path, env_path)
            print("   ✅ .env file created")
            print("   ⚠️  Please edit .env and add your API keys!")
            return False
        else:
            print("   ❌ .env.example not found")
            return False
    
    print("   ✅ .env file exists")
    return True

def check_api_keys():
    """Check if API keys are set"""
    print("\n🔍 Checking API keys...")
    from dotenv import load_dotenv
    load_dotenv()
    
    xai_key = os.getenv("XAI_API_KEY", "")
    tavily_key = os.getenv("TAVILY_API_KEY", "")
    
    if not xai_key or xai_key == "your_xai_api_key_here":
        print("   ❌ XAI_API_KEY not configured")
        print("   Get your key from: https://console.x.ai/")
        return False
    
    print("   ✅ XAI_API_KEY is set")
    
    if not tavily_key or tavily_key == "your_tavily_api_key_here":
        print("   ⚠️  TAVILY_API_KEY not configured (optional)")
        print("   System will use DuckDuckGo as fallback")
    else:
        print("   ✅ TAVILY_API_KEY is set")
    
    return True

def check_dependencies():
    """Check if all dependencies are installed"""
    print("\n🔍 Checking dependencies...")
    
    required_packages = [
        'langgraph',
        'langchain',
        'openai',
        'chromadb',
        'sentence_transformers',
        'yfinance',
        'pandas',
        'sqlalchemy',
        'loguru',
        'tenacity',
        'python-dotenv'
    ]
    
    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"   ✅ {package}")
        except ImportError:
            print(f"   ❌ {package}")
            missing.append(package)
    
    if missing:
        print(f"\n   Missing packages: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    return True

def check_directories():
    """Check and create required directories"""
    print("\n🔍 Checking directories...")
    
    directories = [
        "data",
        "data/chroma_db",
        "outputs",
        "logs",
        "logs/research_history"
    ]
    
    for directory in directories:
        path = Path(directory)
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
            print(f"   ✅ Created: {directory}")
        else:
            print(f"   ✅ Exists: {directory}")
    
    return True

def test_imports():
    """Test critical imports"""
    print("\n🔍 Testing imports...")
    
    try:
        from src.config.settings import get_settings
        print("   ✅ Config module")
        
        from src.utils.logger import get_logger
        print("   ✅ Logger module")
        
        from src.models.grok_client import get_grok_client
        print("   ✅ Grok client")
        
        from src.agents.orchestrator import get_orchestrator
        print("   ✅ Orchestrator")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Import error: {str(e)}")
        return False

def test_grok_connection():
    """Test Grok API connection"""
    print("\n🔍 Testing Grok API connection...")
    
    try:
        from src.models.grok_client import get_grok_client
        
        grok = get_grok_client()
        if grok.validate_api_connection():
            print("   ✅ Grok API connection successful")
            return True
        else:
            print("   ❌ Grok API connection failed")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        return False

def main():
    """Run all validation checks"""
    print("="*80)
    print("Financial Deep Research Agent - Setup Validation")
    print("="*80)
    
    checks = [
        ("Python Version", check_python_version),
        (".env File", check_env_file),
        ("API Keys", check_api_keys),
        ("Dependencies", check_dependencies),
        ("Directories", check_directories),
        ("Imports", test_imports),
        ("Grok API", test_grok_connection)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n   ❌ Unexpected error in {name}: {str(e)}")
            results.append((name, False))
    
    # Summary
    print("\n" + "="*80)
    print("VALIDATION SUMMARY")
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status:12} {name}")
    
    print("="*80)
    print(f"Result: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n🎉 All checks passed! You're ready to start researching!")
        print("\nNext steps:")
        print("1. Run demo: python src/main.py --demo")
        print("2. Or start interactive mode: python src/main.py")
        print("\nSee QUICKSTART.md for example queries.")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above and run again.")
        print("For help, see README.md or QUICKSTART.md")
        return 1

if __name__ == "__main__":
    sys.exit(main())
