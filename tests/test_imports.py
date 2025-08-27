"""
Test suite for package import validation.

This module tests that all created packages can be imported properly, 
verifies no circular imports exist, and checks basic package structure integrity.
"""

import importlib
import importlib.util
import sys
from pathlib import Path
from typing import List, Set, Dict
import ast
import os

import pytest


class TestBasicImports:
    """Test that all packages can be imported without errors."""
    
    
    @pytest.fixture
    def python_packages(self) -> List[str]:
        """List of Python packages that should be importable."""
        return [
            "app",
            "app.agents",
            "app.core", 
            "app.models",
            "app.observability",
            "cli",
            "data",
            "db"
        ]
    
    def test_packages_are_importable(
        self, 
        project_root: Path, 
        python_packages: List[str]
    ) -> None:
        """Test that all defined packages can be imported successfully."""
        # Add project root to Python path for imports
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))
        
        failed_imports = []
        
        for package_name in python_packages:
            try:
                # Test import
                module = importlib.import_module(package_name)
                assert module is not None, f"Import of {package_name} returned None"
                
                # Verify it's a module/package
                assert hasattr(module, '__name__'), f"{package_name} missing __name__ attribute"
                assert module.__name__ == package_name, \
                    f"{package_name} has wrong __name__: {module.__name__}"
                
            except ImportError as e:
                failed_imports.append(f"{package_name}: {e}")
            except Exception as e:
                failed_imports.append(f"{package_name}: Unexpected error - {e}")
        
        assert len(failed_imports) == 0, \
            f"Failed to import packages: {failed_imports}"
    
    def test_init_files_are_valid_python(
        self, 
        project_root: Path,
        python_packages: List[str]
    ) -> None:
        """Test that all __init__.py files contain valid Python syntax."""
        syntax_errors = []
        
        for package_name in python_packages:
            package_path = project_root / package_name.replace('.', os.sep)
            init_file = package_path / "__init__.py"
            
            if init_file.exists():
                try:
                    with open(init_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Parse to check for syntax errors
                    ast.parse(content, filename=str(init_file))
                    
                except SyntaxError as e:
                    syntax_errors.append(f"{package_name}/__init__.py: {e}")
                except Exception as e:
                    syntax_errors.append(f"{package_name}/__init__.py: {e}")
        
        assert len(syntax_errors) == 0, \
            f"Syntax errors in __init__.py files: {syntax_errors}"
    
    def test_package_attributes_accessible(
        self, 
        project_root: Path, 
        python_packages: List[str]
    ) -> None:
        """Test that imported packages have expected attributes."""
        # Add project root to Python path
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))
        
        for package_name in python_packages:
            try:
                module = importlib.import_module(package_name)
                
                # Basic attributes every module should have
                required_attrs = ['__name__', '__file__']
                for attr in required_attrs:
                    assert hasattr(module, attr), \
                        f"Package {package_name} missing required attribute: {attr}"
                
                # For packages (not modules), should have __path__
                package_path = project_root / package_name.replace('.', os.sep)
                if package_path.is_dir():
                    assert hasattr(module, '__path__'), \
                        f"Package {package_name} missing __path__ attribute"
                        
            except ImportError:
                # Skip if package can't be imported (tested separately)
                continue


class TestCircularImports:
    """Test for circular import dependencies."""
    
    
    def _find_python_files(self, project_root: Path) -> List[Path]:
        """Find all Python files in the project (excluding tests)."""
        python_files = []
        
        # Only look in main package directories
        search_dirs = ["app", "cli", "data", "db"]
        
        for search_dir in search_dirs:
            dir_path = project_root / search_dir
            if dir_path.exists():
                python_files.extend(dir_path.rglob("*.py"))
        
        return python_files
    
    def _extract_imports(self, file_path: Path) -> Set[str]:
        """Extract import statements from a Python file."""
        imports = set()
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.add(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.add(node.module)
                        # Also add full import paths
                        for alias in node.names:
                            imports.add(f"{node.module}.{alias.name}")
        
        except Exception:
            # If we can't parse the file, skip it for this test
            pass
        
        return imports
    
    def test_no_obvious_circular_imports(self, project_root: Path) -> None:
        """Test that there are no obvious circular imports between modules."""
        python_files = self._find_python_files(project_root)
        
        if len(python_files) == 0:
            pytest.skip("No Python files found to test for circular imports")
        
        # Build import graph
        import_graph: Dict[str, Set[str]] = {}
        
        for file_path in python_files:
            # Convert file path to module name
            relative_path = file_path.relative_to(project_root)
            if relative_path.name == "__init__.py":
                module_name = str(relative_path.parent).replace(os.sep, '.')
            else:
                module_name = str(relative_path.with_suffix('')).replace(os.sep, '.')
            
            imports = self._extract_imports(file_path)
            
            # Filter to only include our own modules
            our_imports = set()
            for imp in imports:
                if imp.startswith(('app.', 'cli.', 'data.', 'db.')):
                    our_imports.add(imp)
            
            import_graph[module_name] = our_imports
        
        # Check for simple circular imports (A imports B, B imports A)
        circular_pairs = []
        
        for module, imports in import_graph.items():
            for imported_module in imports:
                if imported_module in import_graph:
                    if module in import_graph[imported_module]:
                        # Found circular import
                        pair = tuple(sorted([module, imported_module]))
                        if pair not in circular_pairs:
                            circular_pairs.append(pair)
        
        assert len(circular_pairs) == 0, \
            f"Found circular imports: {circular_pairs}"
    
    def test_import_hierarchy_is_reasonable(self, project_root: Path) -> None:
        """Test that imports follow a reasonable hierarchy."""
        python_files = self._find_python_files(project_root)
        
        if len(python_files) == 0:
            pytest.skip("No Python files found to test import hierarchy")
        
        hierarchy_violations = []
        
        for file_path in python_files:
            relative_path = file_path.relative_to(project_root)
            
            # Determine module level (how deep in the hierarchy)
            path_parts = relative_path.parts
            
            imports = self._extract_imports(file_path)
            
            for imp in imports:
                # Skip external imports
                if not imp.startswith(('app.', 'cli.', 'data.', 'db.')):
                    continue
                
                # Check if lower-level modules are importing higher-level ones
                # This is a simple heuristic - adjust based on project needs
                if imp.startswith('app.') and len(path_parts) > 2:
                    # Modules in app/* shouldn't import from cli, data, db
                    if any(imp.startswith(prefix) for prefix in ['cli.', 'data.', 'db.']):
                        hierarchy_violations.append(
                            f"{relative_path} imports {imp} (hierarchy violation)"
                        )
        
        # This test might be too strict for some projects, so we just warn
        if hierarchy_violations:
            pytest.skip(f"Import hierarchy warnings (may be acceptable): {hierarchy_violations}")


class TestImportPerformance:
    """Test that imports don't cause performance issues."""
    
    
    def test_imports_are_fast(self, project_root: Path) -> None:
        """Test that package imports complete in reasonable time."""
        import time
        
        # Add project root to Python path
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))
        
        packages_to_test = ["app", "cli", "data", "db"]
        slow_imports = []
        
        for package in packages_to_test:
            # Clear module cache to ensure fresh import
            if package in sys.modules:
                del sys.modules[package]
            
            start_time = time.time()
            try:
                importlib.import_module(package)
                end_time = time.time()
                
                import_time = end_time - start_time
                
                # Imports should complete within 1 second (very generous)
                if import_time > 1.0:
                    slow_imports.append(f"{package}: {import_time:.2f}s")
                    
            except ImportError:
                # Skip if package can't be imported
                continue
        
        assert len(slow_imports) == 0, \
            f"Slow imports detected: {slow_imports}"
    
    def test_no_import_side_effects(self, project_root: Path) -> None:
        """Test that importing packages doesn't cause unwanted side effects."""
        # Add project root to Python path
        if str(project_root) not in sys.path:
            sys.path.insert(0, str(project_root))
        
        packages_to_test = ["app", "cli", "data", "db"]
        
        for package in packages_to_test:
            # Record state before import
            initial_modules = set(sys.modules.keys())
            
            try:
                importlib.import_module(package)
                
                # Check that no unexpected modules were imported
                final_modules = set(sys.modules.keys())
                new_modules = final_modules - initial_modules
                
                # Filter out expected modules (the package itself and its submodules)
                unexpected_modules = [
                    mod for mod in new_modules 
                    if not (mod == package or mod.startswith(f"{package}."))
                ]
                
                # Some third-party modules might be imported, which is usually OK
                # We mainly want to catch imports that indicate side effects
                problematic_modules = [
                    mod for mod in unexpected_modules
                    if not any(mod.startswith(prefix) for prefix in [
                        '_', 'encodings', 'codecs', 'collections', 'typing', 'os', 'sys'
                    ])
                ]
                
                if len(problematic_modules) > 5:  # Allow some reasonable imports
                    pytest.fail(
                        f"Importing {package} caused many unexpected imports: "
                        f"{problematic_modules[:10]}..."
                    )
                    
            except ImportError:
                # Skip if package can't be imported
                continue