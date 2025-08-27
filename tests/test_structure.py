"""
Test suite for repository structure validation.

This module tests that the repository follows the directory structure 
and Python package conventions specified in CLAUDE.md.
"""

import os
from pathlib import Path
from typing import List, Set

import pytest


class TestDirectoryStructure:
    """Test that required directories exist and follow project specifications."""
    
    
    @pytest.fixture
    def required_directories(self) -> List[str]:
        """List of required top-level directories per CLAUDE.md specification."""
        return [
            "app",
            "app/agents",
            "app/core", 
            "app/models",
            "app/observability",
            "cli",
            "data",
            "data/prices",
            "db",
            "tests",
            "runs"
        ]
    
    @pytest.fixture
    def required_files(self) -> List[str]:
        """List of required files for proper repository setup."""
        return [
            "requirements.txt",
            "CLAUDE.md"
        ]
    
    def test_required_directories_exist(
        self, 
        project_root: Path, 
        required_directories: List[str]
    ) -> None:
        """Test that all required directories exist."""
        for directory in required_directories:
            dir_path = project_root / directory
            assert dir_path.exists(), f"Required directory '{directory}' does not exist"
            assert dir_path.is_dir(), f"'{directory}' exists but is not a directory"
    
    def test_required_files_exist(
        self, 
        project_root: Path, 
        required_files: List[str]
    ) -> None:
        """Test that required files exist at project root."""
        for file_name in required_files:
            file_path = project_root / file_name
            assert file_path.exists(), f"Required file '{file_name}' does not exist"
            assert file_path.is_file(), f"'{file_name}' exists but is not a file"
    
    def test_runs_directory_is_empty_or_contains_timestamp_dirs(
        self, 
        project_root: Path
    ) -> None:
        """Test that runs directory is empty or contains only timestamp subdirectories."""
        runs_dir = project_root / "runs"
        if not runs_dir.exists():
            return
        
        # Runs directory should be empty in fresh repo or contain timestamp-named dirs
        contents = list(runs_dir.iterdir())
        for item in contents:
            if item.is_dir():
                # Directory names should look like timestamps (basic validation)
                assert len(item.name) >= 8, f"Run directory '{item.name}' doesn't follow timestamp naming"
            else:
                # Allow common maintenance files like .gitkeep
                if item.name not in ['.gitkeep', '.keep', 'README.md']:
                    pytest.fail(f"Runs directory should only contain subdirectories or maintenance files, found: {item.name}")


class TestPythonPackageStructure:
    """Test that Python packages are properly structured with __init__.py files."""
    
    
    @pytest.fixture
    def python_packages(self) -> List[str]:
        """List of directories that should be Python packages (have __init__.py)."""
        return [
            "app",
            "app/agents",
            "app/core",
            "app/models", 
            "app/observability",
            "cli",
            "data",
            "db",
            "tests"
        ]
    
    def test_init_files_exist(
        self, 
        project_root: Path, 
        python_packages: List[str]
    ) -> None:
        """Test that all Python packages have __init__.py files."""
        for package in python_packages:
            package_path = project_root / package
            init_file = package_path / "__init__.py"
            
            if package_path.exists():
                assert init_file.exists(), f"Package '{package}' missing __init__.py file"
                assert init_file.is_file(), f"__init__.py in '{package}' is not a file"
    
    def test_init_files_are_readable(
        self, 
        project_root: Path, 
        python_packages: List[str]
    ) -> None:
        """Test that __init__.py files can be read (basic syntax validation)."""
        for package in python_packages:
            package_path = project_root / package
            init_file = package_path / "__init__.py"
            
            if init_file.exists():
                try:
                    with open(init_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    # Basic validation - should be valid text
                    assert isinstance(content, str), f"__init__.py in '{package}' is not readable text"
                except UnicodeDecodeError:
                    pytest.fail(f"__init__.py in '{package}' contains invalid UTF-8")
                except Exception as e:
                    pytest.fail(f"Cannot read __init__.py in '{package}': {e}")
    
    def test_no_unexpected_init_files(self, project_root: Path) -> None:
        """Test that __init__.py files only exist in intended package directories."""
        expected_packages = {
            "app", "app/agents", "app/core", "app/models", "app/observability",
            "cli", "data", "db", "tests"
        }
        
        # Find all __init__.py files
        init_files = list(project_root.rglob("__init__.py"))
        
        for init_file in init_files:
            # Get relative path from project root
            relative_path = init_file.parent.relative_to(project_root)
            relative_str = str(relative_path).replace(os.sep, "/")
            
            assert relative_str in expected_packages, \
                f"Unexpected __init__.py found in '{relative_str}'"


class TestProjectCompliance:
    """Test that project structure follows CLAUDE.md specifications."""
    
    
    def test_claude_md_exists_and_readable(self, project_root: Path) -> None:
        """Test that CLAUDE.md exists and contains project guidelines."""
        claude_md = project_root / "CLAUDE.md"
        assert claude_md.exists(), "CLAUDE.md file does not exist"
        
        with open(claude_md, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Verify it contains key sections mentioned in the specification
        required_sections = [
            "Project Overview",
            "Development Guidelines", 
            "File Structure",
            "Testing Style"
        ]
        
        for section in required_sections:
            assert section in content, f"CLAUDE.md missing required section: {section}"
    
    def test_no_premature_abstractions_in_structure(self, project_root: Path) -> None:
        """Test that directory structure is simple and follows 'no premature abstractions' rule."""
        # Should not have deeply nested directory structures (>3 levels from project root)
        max_depth = 3
        
        for root, dirs, files in os.walk(project_root):
            # Skip .git and other version control directories
            if '.git' in Path(root).parts:
                continue
            depth = len(Path(root).relative_to(project_root).parts)
            if depth > max_depth:
                pytest.fail(f"Directory structure too deep (>{max_depth} levels): {root}")
    
    def test_reserved_directories_not_present(self, project_root: Path) -> None:
        """Test that common problematic directories are not present."""
        # Directories that shouldn't exist in a fresh repo
        forbidden_dirs = {
            "__pycache__",
            ".pytest_cache", 
            "node_modules",
            ".git" # Should exist but we don't want to test it
        }
        
        for item in project_root.iterdir():
            if item.is_dir() and item.name in forbidden_dirs and item.name != ".git":
                # .pytest_cache is created by pytest itself and should be expected during testing
                if item.name != ".pytest_cache":
                    pytest.fail(f"Found problematic directory that should be gitignored: {item.name}")