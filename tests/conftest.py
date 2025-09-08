import sys
from pathlib import Path


def pytest_configure():
    # Ensure the layer package path is importable in tests
    root = Path(__file__).resolve().parents[1]
    layer_path = root / "layers" / "mealcore" / "python"
    sys.path.insert(0, str(layer_path))

