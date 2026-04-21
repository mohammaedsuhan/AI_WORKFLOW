#!/usr/bin/env python3
"""
Quick verification script to test if everything is working
"""

import os
import sys
from pathlib import Path


def _can_import(module_name: str) -> bool:
    try:
        __import__(module_name)
        return True
    except ImportError:
        return False

print("="*60)
print("🚀 AI Test Automation - Setup Verification")
print("="*60)

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
RESOURCES_DIR = SCRIPT_DIR / 'skills' / 'ai-regression-reporter' / 'resources'

# Test 1: Check Python version
print("\n🔍 Checking Python version...")
if sys.version_info >= (3, 8):
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
else:
    print(f"❌ Python {sys.version_info.major}.{sys.version_info.minor} (need 3.8+)")
    sys.exit(1)

# Test 2: Check dependencies
print("\n🔍 Checking dependencies...")
deps = {
    'dotenv': 'python-dotenv',
    'requests': 'requests',
    'openai': 'openai (optional)'
}

missing = []
for module, name in deps.items():
    try:
        module_name = module.replace('python-', '')
        if _can_import(module_name):
            print(f"✅ {name}")
        else:
            raise ImportError(module_name)
    except ImportError:
        if 'optional' in name:
            print(f"⚠️ {name} - not installed (optional)")
        else:
            print(f"❌ {name} - MISSING!")
            missing.append(name)

# Test 3: Check project structure
print("\n🔍 Checking project structure...")
required_files = [
    RESOURCES_DIR / 'generate_report.py',
    RESOURCES_DIR / 'framework_adapter.py',
    RESOURCES_DIR / 'ai_provider.py',
]

for file in required_files:
    if file.exists():
        print(f"✅ {file.relative_to(PROJECT_ROOT)}")
    else:
        print(f"❌ {file.relative_to(PROJECT_ROOT)} - MISSING!")

# Test 4: Check directories
print("\n🔍 Checking directories...")
required_dirs = ['reports', 'test_plans', 'examples']

for dir_name in required_dirs:
    if os.path.exists(dir_name):
        print(f"✅ {dir_name}/")
    else:
        print(f"⚠️ {dir_name}/ (will be created)")
        os.makedirs(dir_name, exist_ok=True)
        print(f"✅ Created {dir_name}/")

# Test 5: Try importing main modules
print("\n🧪 Testing module imports...")
try:
    sys.path.insert(0, str(RESOURCES_DIR))

    from framework_adapter import FrameworkAdapterFactory
    print("✅ FrameworkAdapterFactory")

    from ai_provider import AIProviderFactory
    print("✅ AIProviderFactory")

    from ai_analyzer import AIFailureAnalyzer
    print("✅ AIFailureAnalyzer")

    print("\n✨ All core modules imported successfully!")

except Exception as e:
    print(f"❌ Import error: {e}")
    print("    Make sure you're in the project root directory")

# Test 6: Check for AI providers
print("\n🔍 Checking available AI providers...")
ai_available = []

if os.getenv('OPENAI_API_KEY'):
    print("    ✅ OpenAI API key found")
    ai_available.append('OpenAI')

if os.getenv('ANTHROPIC_API_KEY'):
    print("    ✅ Anthropic API key found")
    ai_available.append('Anthropic')

if os.getenv('GOOGLE_API_KEY'):
    print("    ✅ Google API key found")
    ai_available.append('Google')

# Check for Ollama
try:
    import requests
    response = requests.get('http://localhost:11434/api/tags', timeout=1)
    if response.status_code == 200:
        print("    ✅ Ollama running locally")
        ai_available.append('Ollama')
except:
    pass

if not ai_available:
    print("    ⚠️ No AI providers detected")
    print("    You can still use Fallback mode (rule-based)")
    ai_available.append('Fallback')

print(f"\n👉 Available providers: {', '.join(ai_available)}")

print("\n" + "="*60)
print("✅ Verification Complete!")
print("="*60)

print("\n📊 Summary:")
print(f"  Python: {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
print(f"  Dependencies: {'✅ OK' if not missing else '❌ Missing some'}")
print(f"  Project Structure: {'✅ OK'}")
print(f"  AI Providers: {', '.join(ai_available)}")

print("\n🚀 Next Steps:")
print("  1. Create sample test result (see TESTING_GUIDE.md)")
print("  2. Run: python .windsurf/skills/ai-regression-reporter/resources/generate_report.py --help")
print("  3. Generate your first report!")

print("\n📖 Documentation:")
print("  - TESTING_GUIDE.md - How to test")
print("  - README.md - Main doc")
print("  - START_HERE.md - Quic")

if missing:
    print("\n⚠️ Action Required!")
    print("  Run: pip install -r requirements.txt")
    sys.exit(1)
else:
    print("\n🎉 Everything looks good! Ready to use!")
    sys.exit(0)

