import importlib.util
from pathlib import Path

from shift.counterfactual.triage import Session

_spec = importlib.util.spec_from_file_location(
    "loo_first", Path(__file__).resolve().parents[1] / "experiments" / "loo_first.py")
lf = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lf)


def _sess(units, valid_fn, requires=None):
    return Session(units, lambda c: "valid" if valid_fn(c) else "goal_fail", requires=requires or {})


def test_kappa_is_downward_closure_of_rejections():
    loo = {"a": "goal_fail", "b": "valid", "c": "error", "d": "invalid", "e": "pres_fail"}
    req = {"a": {"b"}, "b": {"c"}, "e": set()}
    assert lf.kappa_of(loo, req) == frozenset({"a", "b", "c", "d", "e"})
    assert lf.kappa_of({"a": "valid", "b": "error"}, {}) == frozenset()


def test_withdraw_removes_up_set():
    req = {"b": {"a"}, "c": {"b"}}
    assert lf.withdraw({"a", "b", "c", "d"}, "a", req) == frozenset({"d"})
    assert lf.withdraw({"a", "b", "c", "d"}, "c", req) == frozenset({"a", "b", "d"})


def test_monotone_without_joint_roles_returns_kappa_without_fallback():
    # valid iff {a, b} present (monotone); c, d unneeded; b requires a
    s = _sess(list("abcd"), lambda c: {"a", "b"} <= c, {"b": {"a"}})
    res = lf.loo_first(s)
    assert res["kappa"] == ["a", "b"] and not res["fallback"] and res["witness"] == ["a", "b"]
    # full, repeat, empty, 4 LOO withdrawals, kappa; minimality withdrawals are new: {} cached, {a}
    assert res["oracle_calls"] == 3 + 4 + 1 + 1
    s2 = _sess(list("abcd"), lambda c: {"a", "b"} <= c, {"b": {"a"}})
    w, _ = lf.shift_replay(s2)
    assert w == res["witness"]


def test_minimality_pass_shrinks_non_minimal_kappa():
    # non-monotone: removing a alone breaks the full patch, but {b} alone is valid
    def ok(c):
        return c == frozenset("b") or {"a", "b"} <= c
    s = _sess(list("abc"), ok)
    res = lf.loo_first(s)
    assert res["kappa"] == ["a", "b"] and res["kappa_outcome"] == "valid"
    assert res["witness"] == ["b"] and not res["fallback"]


def test_joint_roles_fall_back_to_shift_reduction():
    # a and b are interchangeable (either suffices): both LOO withdrawals valid -> kappa empty
    s = _sess(list("abc"), lambda c: bool({"a", "b"} & c))
    res = lf.loo_first(s)
    assert res["kappa"] == [] and res["fallback"]
    s2 = _sess(list("abc"), lambda c: bool({"a", "b"} & c))
    w, _ = lf.shift_replay(s2)
    assert res["witness"] == w and len(w) == 1
