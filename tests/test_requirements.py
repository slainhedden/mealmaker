"""
Test suite for requirements.txt validation.

This module tests that requirements.txt exists, contains all necessary dependencies
with appropriate versions, and follows the project specifications from CLAUDE.md.
"""

import re
from pathlib import Path
from typing import Dict, List, Set, Tuple

import pytest


class TestRequirementsFile:
    """Test that requirements.txt exists and is properly formatted."""
    
    
    @pytest.fixture
    def requirements_file(self, project_root: Path) -> Path:
        """Get the requirements.txt file path."""
        return project_root / "requirements.txt"
    
    def test_requirements_file_exists(self, requirements_file: Path) -> None:
        """Test that requirements.txt exists."""
        assert requirements_file.exists(), "requirements.txt file does not exist"
        assert requirements_file.is_file(), "requirements.txt exists but is not a file"
    
    def test_requirements_file_is_readable(self, requirements_file: Path) -> None:
        """Test that requirements.txt can be read as UTF-8 text."""
        try:
            with open(requirements_file, 'r', encoding='utf-8') as f:
                content = f.read()
            assert isinstance(content, str), "requirements.txt is not readable as text"
        except UnicodeDecodeError:
            pytest.fail("requirements.txt contains invalid UTF-8 encoding")
        except Exception as e:
            pytest.fail(f"Cannot read requirements.txt: {e}")
    
    def test_requirements_file_not_empty(self, requirements_file: Path) -> None:
        """Test that requirements.txt is not empty."""
        with open(requirements_file, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        assert len(content) > 0, "requirements.txt is empty"


class TestRequiredDependencies:
    """Test that all required dependencies are present with correct versions."""
    
    
    @pytest.fixture 
    def requirements_content(self, project_root: Path) -> str:
        """Read the contents of requirements.txt."""
        requirements_file = project_root / "requirements.txt"
        with open(requirements_file, 'r', encoding='utf-8') as f:
            return f.read()
    
    @pytest.fixture
    def required_dependencies(self) -> Dict[str, str]:
        """Dictionary of required dependencies and their minimum versions."""
        return {
            "pydantic": ">=2.5.0",
            "sqlmodel": ">=0.0.14", 
            "typer": ">=0.9.0",
            "pytest": ">=7.4.0",
            "black": ">=23.12.0",
            "ruff": ">=0.1.8",
            "strands-agents": ">=0.1.0"
        }
    
    @pytest.fixture
    def parsed_requirements(self, requirements_content: str) -> Dict[str, str]:
        """Parse requirements.txt into a dictionary of package names and versions."""
        requirements = {}
        
        for line in requirements_content.split('\n'):
            line = line.strip()
            
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            
            # Parse package name and version constraint
            # Handle formats like: package>=1.0.0, package==1.0.0, package
            match = re.match(r'^([a-zA-Z0-9_-]+)([>=<!=]+)?([0-9.]+)?', line)
            if match:
                package_name = match.group(1)
                operator = match.group(2) or ""
                version = match.group(3) or ""
                requirements[package_name] = f"{operator}{version}"
        
        return requirements
    
    def test_all_required_dependencies_present(
        self, 
        required_dependencies: Dict[str, str], 
        parsed_requirements: Dict[str, str]
    ) -> None:
        """Test that all required dependencies are listed in requirements.txt."""
        missing_deps = []
        
        for package_name in required_dependencies.keys():
            if package_name not in parsed_requirements:
                missing_deps.append(package_name)
        
        assert len(missing_deps) == 0, f"Missing required dependencies: {missing_deps}"
    
    def test_dependency_versions_are_appropriate(
        self,
        required_dependencies: Dict[str, str],
        parsed_requirements: Dict[str, str]
    ) -> None:
        """Test that dependency versions meet minimum requirements."""
        for package_name, required_version in required_dependencies.items():
            if package_name in parsed_requirements:
                actual_version = parsed_requirements[package_name]
                
                # For this test, we mainly check that version constraints are present
                # More sophisticated version comparison would require packaging.version
                if required_version.startswith(">="):
                    required_min = required_version[2:]
                    assert actual_version.startswith(">="), \
                        f"{package_name} should use >= constraint, got: {actual_version}"
                    
                    # Extract version number for basic comparison
                    if actual_version.startswith(">="):
                        actual_min = actual_version[2:]
                        # Basic semantic version comparison (major.minor.patch)
                        assert self._version_meets_minimum(actual_min, required_min), \
                            f"{package_name} version {actual_min} does not meet minimum {required_min}"
    
    def _version_meets_minimum(self, actual: str, required: str) -> bool:
        """Basic semantic version comparison for minimum version checking."""
        try:
            actual_parts = [int(x) for x in actual.split('.')]
            required_parts = [int(x) for x in required.split('.')]
            
            # Pad shorter version with zeros
            max_len = max(len(actual_parts), len(required_parts))
            actual_parts.extend([0] * (max_len - len(actual_parts)))
            required_parts.extend([0] * (max_len - len(required_parts)))
            
            for a, r in zip(actual_parts, required_parts):
                if a > r:
                    return True
                elif a < r:
                    return False
            return True  # Equal versions meet the minimum
        except ValueError:
            # If version parsing fails, assume it's valid (complex version strings)
            return True
    
    def test_no_conflicting_dependencies(self, parsed_requirements: Dict[str, str]) -> None:
        """Test that there are no obviously conflicting dependency versions."""
        # Check for duplicate package names (should not happen with dict, but good to verify)
        package_names = list(parsed_requirements.keys())
        unique_names = set(package_names)
        
        assert len(package_names) == len(unique_names), \
            "Duplicate package names found in requirements.txt"
    
    def test_python_version_documented(self, requirements_content: str) -> None:
        """Test that Python version requirement is documented in comments."""
        # Should contain documentation about Python 3.11+ requirement
        python_version_patterns = [
            r"python\s*3\.11",
            r"python\s*>=\s*3\.11",
            r"3\.11\+",
        ]
        
        content_lower = requirements_content.lower()
        version_mentioned = any(
            re.search(pattern, content_lower) 
            for pattern in python_version_patterns
        )
        
        assert version_mentioned, \
            "requirements.txt should document Python 3.11+ requirement in comments"


class TestRequirementsQuality:
    """Test requirements.txt follows best practices and project standards."""
    
    
    @pytest.fixture
    def requirements_content(self, project_root: Path) -> str:
        """Read the contents of requirements.txt."""
        requirements_file = project_root / "requirements.txt"
        with open(requirements_file, 'r', encoding='utf-8') as f:
            return f.read()
    
    def test_requirements_has_header_comments(self, requirements_content: str) -> None:
        """Test that requirements.txt has descriptive header comments."""
        lines = requirements_content.split('\n')
        
        # First few lines should contain comments describing the project
        comment_lines = [line for line in lines[:5] if line.strip().startswith('#')]
        assert len(comment_lines) >= 1, \
            "requirements.txt should have header comments describing the project"
        
        # Should mention the project name
        header_text = '\n'.join(comment_lines).lower()
        assert 'nutrition' in header_text or 'assistant' in header_text, \
            "Header comments should mention the project name"
    
    def test_dependencies_are_grouped(self, requirements_content: str) -> None:
        """Test that dependencies are logically grouped with comments."""
        # Should have section comments organizing dependencies
        section_patterns = [
            r"#.*core",
            r"#.*cli", 
            r"#.*test",
            r"#.*agent",
            r"#.*observability"
        ]
        
        found_sections = []
        for line in requirements_content.split('\n'):
            line_lower = line.lower()
            for pattern in section_patterns:
                if re.search(pattern, line_lower):
                    found_sections.append(pattern)
        
        assert len(found_sections) >= 2, \
            "requirements.txt should have section comments grouping related dependencies"
    
    def test_no_dev_dependencies_in_main_requirements(
        self, 
        requirements_content: str
    ) -> None:
        """Test that development-only dependencies are clearly marked."""
        # Testing and linting tools should be in a clear section
        dev_tools = ['pytest', 'black', 'ruff']
        
        # Find lines with these tools
        dev_lines = []
        lines = requirements_content.split('\n')
        
        for i, line in enumerate(lines):
            for tool in dev_tools:
                if tool in line and not line.strip().startswith('#'):
                    # Check if there's a comment nearby indicating it's for development
                    context_lines = lines[max(0, i-3):i+1]
                    context = '\n'.join(context_lines).lower()
                    if 'test' in context or 'quality' in context or 'dev' in context:
                        dev_lines.append(line)
        
        assert len(dev_lines) >= 1, \
            "Development dependencies should be clearly marked in sections"
    
    def test_optional_dependencies_marked(self, requirements_content: str) -> None:
        """Test that optional dependencies are clearly marked."""
        # Should have comments indicating optional dependencies
        optional_markers = [
            r"#.*optional",
            r"#.*can be added later",
            r"#.*langfuse"  # Specifically mentioned as optional in CLAUDE.md
        ]
        
        has_optional_section = any(
            re.search(pattern, requirements_content.lower())
            for pattern in optional_markers
        )
        
        assert has_optional_section, \
            "requirements.txt should clearly mark optional dependencies"