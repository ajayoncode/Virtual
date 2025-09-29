#!/usr/bin/env python3
"""
Simple test script to verify the FastAPI file manager application
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported."""
    try:
        import fastapi
        import uvicorn
        import jinja2
        print("✅ All required modules imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_file_structure():
    """Test if all required files exist."""
    required_files = [
        "main.py",
        "requirements.txt",
        "run.sh",
        "templates/index.html",
        "static/style.css",
        "static/app.js"
    ]
    
    all_exist = True
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ {file_path} exists")
        else:
            print(f"❌ {file_path} missing")
            all_exist = False
    
    return all_exist

def test_configuration():
    """Test configuration files."""
    config_files = ["../pinned_items.json", "../project_ignore"]
    
    for config_file in config_files:
        if Path(config_file).exists():
            print(f"✅ {config_file} exists")
        else:
            print(f"⚠️  {config_file} missing (will be created when needed)")

def main():
    """Run all tests."""
    print("🧪 Testing FastAPI File Manager Setup")
    print("=" * 50)
    
    print("\n📦 Testing imports...")
    imports_ok = test_imports()
    
    print("\n📁 Testing file structure...")
    files_ok = test_file_structure()
    
    print("\n⚙️  Testing configuration...")
    test_configuration()
    
    print("\n" + "=" * 50)
    if imports_ok and files_ok:
        print("🎉 All tests passed! Ready to run the application.")
        print("\nTo start the application:")
        print("1. cd fastapi_file_manager")
        print("2. pip install -r requirements.txt")
        print("3. ./run.sh")
        print("4. Open http://localhost:8000 in your browser")
    else:
        print("❌ Some tests failed. Please check the issues above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
