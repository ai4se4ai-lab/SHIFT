import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "single_revert", Path(__file__).resolve().parents[1] / "experiments" / "single_revert_baseline.py")
sr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sr)

# toy: c requires b, b requires a (import a <- use in b <- use in c); d independent
REQ = {"b": {"a"}, "c": {"b"}, "d": set()}
UIDS = ["a", "b", "c", "d"]


def test_units_with_dependents_uses_transitive_upset():
    dep = sr.units_with_dependents(UIDS, REQ)
    assert dep == {"a": {"b", "c"}, "b": {"c"}}
    assert "c" not in dep and "d" not in dep


def test_variant_keeps_dependents():
    assert sr.variant(UIDS, "a") == frozenset({"b", "c", "d"})


def test_baseline_label_needed_unless_valid():
    assert sr.baseline_label("valid") == "unneeded"
    for o in ("invalid", "goal_fail", "pres_fail", "error", "unknown"):
        assert sr.baseline_label(o) == "needed"
