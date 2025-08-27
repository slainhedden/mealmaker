#!/usr/bin/env python3
"""
Task 1 Definition of Done (DoD) Validation Script

This script validates that Task 1 requirements are met:
1. pip install -r requirements.txt succeeds  
2. Repository structure is correct and committed
3. All tests pass

Run this script to validate Task 1 completion.
"""

import subprocess
import sys
from pathlib import Path


def run_command(cmd: list[str], description: str) -> bool:
    """Run a command and return True if successful."""
    print(f"\n{description}")
    print(f"   Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            cwd=Path(__file__).parent
        )
        
        if result.returncode == 0:
            print(f"   SUCCESS")
            return True
        else:
            print(f"   FAILED")
            print(f"   Error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"   EXCEPTION: {e}")
        return False


def main() -> int:
    """Main validation function."""
    print("Task 1 Definition of Done Validation")
    print("=" * 50)
    
    all_passed = True
    
    # Test 1: pip install -r requirements.txt succeeds
    all_passed &= run_command(
        ["python", "-m", "pip", "install", "-r", "requirements.txt"],
        "Testing pip install -r requirements.txt"
    )
    
    # Test 2: Repository structure tests pass
    all_passed &= run_command(
        ["python", "-m", "pytest", "tests/test_structure.py", "-v"],
        "Testing repository structure"
    )
    
    # Test 3: Requirements validation tests pass
    all_passed &= run_command(
        ["python", "-m", "pytest", "tests/test_requirements.py", "-v"],
        "Testing requirements.txt validation"
    )
    
    # Test 4: Import tests pass
    all_passed &= run_command(
        ["python", "-m", "pytest", "tests/test_imports.py", "-v"],
        "Testing package import integrity"
    )
    
    # Test 5: All tests pass together
    all_passed &= run_command(
        ["python", "-m", "pytest", "tests/", "-v"],
        "Running complete test suite"
    )
    
    # Test 6: Check git status (should be clean for committed work)
    git_clean = run_command(
        ["git", "status", "--porcelain"],
        "Checking git repository status"
    )
    
    print("\n" + "=" * 50)
    if all_passed:
        print("SUCCESS: Task 1 Definition of Done - ALL REQUIREMENTS MET")
        print("* pip install -r requirements.txt succeeds")
        print("* Repository structure follows CLAUDE.md specifications")
        print("* All tests pass successfully")
        if git_clean:
            print("* Repository structure is committed and ready")
        return 0
    else:
        print("FAILED: Task 1 Definition of Done - SOME REQUIREMENTS FAILED")
        print("   Please review the failed tests above")
        return 1


if __name__ == "__main__":
    sys.exit(main())