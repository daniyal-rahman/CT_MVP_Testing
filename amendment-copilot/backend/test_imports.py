#!/usr/bin/env python3
"""
Test script to verify all imports and basic functionality
"""
import sys

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        from app.config import settings
        print("✓ Config imported")
    except Exception as e:
        print(f"✗ Config import failed: {e}")
        return False
    
    try:
        from app.database import engine, Base, get_db
        print("✓ Database imported")
    except Exception as e:
        print(f"✗ Database import failed: {e}")
        return False
    
    try:
        from app.models import Amendment, ProtocolChange, SystemImpact, Instruction
        print("✓ Models imported")
    except Exception as e:
        print(f"✗ Models import failed: {e}")
        return False
    
    try:
        from app.services.file_service import FileService
        print("✓ FileService imported")
    except Exception as e:
        print(f"✗ FileService import failed: {e}")
        return False
    
    try:
        from app.parsers import get_parser, TextCleaner
        print("✓ Parsers imported")
    except Exception as e:
        print(f"✗ Parsers import failed: {e}")
        return False
    
    try:
        from app.llm.providers import get_llm_provider
        print("✓ LLM providers imported")
    except Exception as e:
        print(f"✗ LLM providers import failed: {e}")
        return False
    
    try:
        from app.main import app
        print("✓ FastAPI app imported")
    except Exception as e:
        print(f"✗ FastAPI app import failed: {e}")
        return False
    
    print("\n✅ All imports successful!")
    return True

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)

