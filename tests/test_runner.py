import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import run_extension as rx  # noqa: E402


def _pkg(tmp_path, tamper=False):
    (tmp_path / "PROTOCOL.md").write_text("sealed\n")
    (tmp_path / "results").mkdir()
    digest = rx.integrity.sha256_file(str(tmp_path / "PROTOCOL.md"))
    (tmp_path / "results/freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": digest}}))
    if tamper:
        (tmp_path / "PROTOCOL.md").write_text("edited after the seal\n")
    return str(tmp_path)


def test_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        rx.preflight(str(tmp_path), str(tmp_path / "results/extension"))


def test_refuses_broken_seal(tmp_path):
    pkg = _pkg(tmp_path, tamper=True)
    with pytest.raises(SystemExit, match="seal broken"):
        rx.preflight(pkg, os.path.join(pkg, "results/extension"))


def test_refuses_existing_results(tmp_path):
    pkg = _pkg(tmp_path)
    os.makedirs(os.path.join(pkg, "results/extension"))
    with pytest.raises(SystemExit, match="never overwritten"):
        rx.preflight(pkg, os.path.join(pkg, "results/extension"))


def test_preflight_passes_on_intact_seal(tmp_path):
    pkg = _pkg(tmp_path)
    rx.preflight(pkg, os.path.join(pkg, "results/extension"))


def test_verdict_rules():
    assert rx.verdict([-0.01, 0.015], True).startswith("supports")
    assert rx.verdict([-0.05, -0.03], True).startswith("refutes")
    assert rx.verdict([0.03, 0.05], True).startswith("refutes")
    assert rx.verdict([-0.03, 0.0], True).startswith("inconclusive")
    assert rx.verdict([-0.01, 0.01], False).startswith("inconclusive")


def test_analyse_small_synthetic():
    rng = np.random.default_rng(3)
    true = np.array([0.0, 0.5, 1.0, 1.5, 2.0])
    a = rng.integers(0, 5, 4000)
    b = (a + rng.integers(1, 5, 4000)) % 5
    out = (rng.random(4000) < 1.0 / (1.0 + np.exp(-(true[a] - true[b])))).astype(float)
    s = dict(rx.SETTINGS, bootstrap=3, paper_elo_orders=4, epochs=6, average_last=3)
    res = rx.analyse([f"m{i}" for i in range(5)], a, b, out, s)
    assert res["full_data"]["triples"] == 10
    assert res["full_data"]["preserved"]["bradley_terry"] == 10
    assert len(res["replicates"]) == 3
    assert set(res["full_data"]["discordant"]) == {"converged_only", "bradley_terry_only"}
    assert res["primary"]["verdict"]
