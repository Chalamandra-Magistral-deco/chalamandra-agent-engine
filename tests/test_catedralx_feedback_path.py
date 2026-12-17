import pytest

from api import catedralx_feedback


def _make_checkout(path):
    target = path / "elite" / "FEX" / "GOVERNANCE" / "economic_cycle.py"
    target.parent.mkdir(parents=True)
    target.write_text("# test checkout\\n", encoding="utf-8")
    return path


@pytest.mark.parametrize("dirname", ["CatedralX", "catedralx"])
def test_resolves_sibling_checkout_case_insensitively(tmp_path, monkeypatch, dirname):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    fake_agents = workspace / "chalamandra-agent-engine"
    api_dir = fake_agents / "api"
    api_dir.mkdir(parents=True)
    monkeypatch.setattr(catedralx_feedback, "__file__", str(api_dir / "catedralx_feedback.py"))
    monkeypatch.delenv("CATEDRALX_PATH", raising=False)
    checkout = _make_checkout(workspace / dirname)

    assert catedralx_feedback._catedralx_root() == checkout.resolve()


def test_invalid_explicit_path_does_not_fall_back_to_sibling(tmp_path, monkeypatch):
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    api_dir = workspace / "chalamandra-agent-engine" / "api"
    api_dir.mkdir(parents=True)
    monkeypatch.setattr(catedralx_feedback, "__file__", str(api_dir / "catedralx_feedback.py"))
    _make_checkout(workspace / "CatedralX")
    configured = tmp_path / "wrong-checkout"
    configured.mkdir()
    monkeypatch.setenv("CATEDRALX_PATH", str(configured))

    with pytest.raises(FileNotFoundError, match="CATEDRALX_PATH"):
        catedralx_feedback._catedralx_root()
