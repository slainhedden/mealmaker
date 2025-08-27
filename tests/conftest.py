"""
Shared pytest configuration and fixtures for the Nutrition Assistant App test suite.

This module provides common fixtures and test configuration that can be used
across all test modules in the suite.
"""

import os
import sys
import tempfile
from pathlib import Path
from typing import Generator, Dict, Any

import pytest


@pytest.fixture(scope="session")
def project_root() -> Path:
    """
    Get the absolute path to the project root directory.
    
    This fixture is session-scoped so it's computed once and reused
    across all tests in the session.
    """
    return Path(__file__).parent.parent


@pytest.fixture(scope="session", autouse=True)
def setup_python_path(project_root: Path) -> Generator[None, None, None]:
    """
    Automatically add the project root to Python path for all tests.
    
    This ensures that imports of project modules work correctly during testing.
    The autouse=True means this fixture runs automatically for all tests.
    """
    original_path = sys.path.copy()
    
    # Add project root to the beginning of Python path
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    
    yield
    
    # Restore original path after tests
    sys.path[:] = original_path


@pytest.fixture
def temp_directory() -> Generator[Path, None, None]:
    """
    Create a temporary directory for test artifacts.
    
    The directory is automatically cleaned up after the test completes.
    Useful for tests that need to create temporary files.
    """
    with tempfile.TemporaryDirectory() as temp_dir:
        yield Path(temp_dir)


@pytest.fixture
def sample_requirements_content() -> str:
    """
    Sample requirements.txt content for testing requirements parsing.
    
    This provides a realistic example of what requirements.txt should contain
    according to the project specifications.
    """
    return '''# Nutrition Assistant App - Core Dependencies
# Python 3.11+ required

# Core framework and data models
pydantic>=2.5.0
sqlmodel>=0.0.14

# CLI interface
typer>=0.9.0

# Testing and code quality
pytest>=7.4.0
black>=23.12.0
ruff>=0.1.8

# Multi-agent orchestration
strands-agents>=0.1.0

# Optional: Observability (can be added later)
# langfuse>=2.0.0
'''


@pytest.fixture
def expected_directory_structure() -> Dict[str, Any]:
    """
    Expected directory structure for the project.
    
    Returns a nested dictionary representing the expected file and directory
    structure according to CLAUDE.md specifications.
    """
    return {
        'directories': [
            'app',
            'app/agents',
            'app/core',
            'app/models', 
            'app/observability',
            'cli',
            'data',
            'data/prices',
            'db',
            'tests',
            'runs'
        ],
        'files': [
            'requirements.txt',
            'CLAUDE.md'
        ],
        'python_packages': [
            'app',
            'app/agents', 
            'app/core',
            'app/models',
            'app/observability',
            'cli',
            'data',
            'db',
            'tests'
        ]
    }


@pytest.fixture
def required_dependencies() -> Dict[str, str]:
    """
    Dictionary of required dependencies and their version constraints.
    
    This matches the dependencies specified in CLAUDE.md and should be
    present in requirements.txt.
    """
    return {
        'pydantic': '>=2.5.0',
        'sqlmodel': '>=0.0.14',
        'typer': '>=0.9.0', 
        'pytest': '>=7.4.0',
        'black': '>=23.12.0',
        'ruff': '>=0.1.8',
        'strands-agents': '>=0.1.0'
    }


@pytest.fixture
def claude_md_required_sections() -> list[str]:
    """
    List of sections that must be present in CLAUDE.md.
    
    These sections are essential for project documentation and guidelines
    as specified in the project requirements.
    """
    return [
        'Project Overview',
        'Development Guidelines',
        'File Structure', 
        'Testing Style',
        'Simplicity Rules'
    ]


# Test configuration
def pytest_configure(config):
    """
    Configure pytest with custom markers and settings.
    """
    config.addinivalue_line(
        "markers", "slow: marks tests as slow (deselect with '-m \"not slow\"')"
    )
    config.addinivalue_line(
        "markers", "integration: marks tests as integration tests"
    )
    config.addinivalue_line(
        "markers", "unit: marks tests as unit tests"
    )


def pytest_collection_modifyitems(config, items):
    """
    Automatically mark tests based on their location and naming patterns.
    """
    for item in items:
        # Mark integration tests
        if "test_integration" in item.nodeid or "integration" in item.nodeid:
            item.add_marker(pytest.mark.integration)
        
        # Mark unit tests (most tests should be unit tests)
        elif "test_unit" in item.nodeid or item.nodeid.startswith("tests/test_"):
            item.add_marker(pytest.mark.unit)
        
        # Mark slow tests based on naming
        if "slow" in item.name.lower() or "performance" in item.name.lower():
            item.add_marker(pytest.mark.slow)


# Custom assertions for better error messages
class ProjectTestHelpers:
    """
    Helper methods for common test assertions specific to this project.
    """
    
    @staticmethod
    def assert_valid_python_package(package_path: Path, package_name: str) -> None:
        """
        Assert that a directory is a valid Python package.
        
        Args:
            package_path: Path to the package directory
            package_name: Name of the package for error messages
        """
        assert package_path.exists(), f"Package directory '{package_name}' does not exist"
        assert package_path.is_dir(), f"'{package_name}' exists but is not a directory"
        
        init_file = package_path / "__init__.py"
        assert init_file.exists(), f"Package '{package_name}' missing __init__.py"
        assert init_file.is_file(), f"__init__.py in '{package_name}' is not a file"
    
    @staticmethod
    def assert_requirements_line_valid(line: str) -> None:
        """
        Assert that a requirements.txt line is properly formatted.
        
        Args:
            line: A line from requirements.txt
        """
        line = line.strip()
        
        # Skip empty lines and comments
        if not line or line.startswith('#'):
            return
        
        # Should match pattern: package_name[operator]version
        import re
        pattern = r'^[a-zA-Z0-9_-]+([>=<!]=?[0-9.]+)?$'
        assert re.match(pattern, line), f"Invalid requirements line format: '{line}'"


@pytest.fixture
def test_helpers() -> ProjectTestHelpers:
    """
    Provide access to custom test helper methods.
    """
    return ProjectTestHelpers()


# Cleanup fixtures for integration tests
@pytest.fixture
def clean_import_cache():
    """
    Clean up Python import cache after tests that modify sys.modules.
    
    This prevents tests from interfering with each other when testing imports.
    """
    original_modules = sys.modules.copy()
    yield
    
    # Remove any modules that were imported during the test
    modules_to_remove = []
    for module_name in sys.modules:
        if module_name not in original_modules:
            # Only remove modules from our project to avoid breaking pytest
            if any(module_name.startswith(prefix) for prefix in ['app.', 'cli.', 'data.', 'db.']):
                modules_to_remove.append(module_name)
    
    for module_name in modules_to_remove:
        del sys.modules[module_name]


# Environment setup for tests
@pytest.fixture(autouse=True)
def setup_test_environment():
    """
    Set up the test environment with appropriate settings.
    
    This fixture runs automatically for all tests and ensures consistent
    test environment setup.
    """
    # Set environment variables that might affect tests
    original_env = os.environ.copy()
    
    # Ensure we're not in production mode during tests
    os.environ['TESTING'] = '1'
    
    # Disable any external API calls during tests
    os.environ['DISABLE_EXTERNAL_APIS'] = '1'
    
    yield
    
    # Restore original environment
    os.environ.clear()
    os.environ.update(original_env)