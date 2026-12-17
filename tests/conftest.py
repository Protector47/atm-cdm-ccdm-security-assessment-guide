import copy
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from atm_assess.catalog import get_controls, load_catalog  # noqa: E402


@pytest.fixture(scope="session")
def root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def catalog_data():
    return load_catalog(ROOT / "controls" / "controls.json")


@pytest.fixture(scope="session")
def controls(catalog_data):
    return get_controls(catalog_data)


@pytest.fixture
def fresh_catalog(catalog_data):
    return copy.deepcopy(catalog_data)


@pytest.fixture(scope="session")
def check_repo():
    spec = importlib.util.spec_from_file_location("check_repo", ROOT / "scripts" / "check_repo.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["check_repo"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def make_assessment(controls):
    from atm_assess.catalog import filter_controls

    def _make(terminal="ATM", default="pass", overrides=None):
        overrides = overrides or {}
        applicable = filter_controls(controls, terminal.lower())
        return {
            "schema_version": 1,
            "assessment": {
                "name": "test",
                "terminal_type": terminal,
                "assessor": "t",
                "date": "2026-01-01",
                "sample_data": True,
            },
            "results": [
                {"id": c["id"], "status": overrides.get(c["id"], default), "notes": ""}
                for c in applicable
            ],
        }

    return _make
