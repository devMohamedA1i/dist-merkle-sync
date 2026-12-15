from dist_merkle_sync import build_tree, sync_plan
from dist_merkle_sync.cli import main


def test_proof_verification():
    tree = build_tree(["a", "b", "c", "d", "e"])
    proof = tree.proof(2)
    assert tree.verify(2, "c", proof) is True
    assert tree.verify(2, "tampered", proof) is False


def test_sync_plan_diffs():
    plan = sync_plan(["a", "b", "old"], ["a", "b", "new", "extra"])
    assert plan["equal"] is False
    assert plan["changed"] == [{"index": 2, "local": "old", "remote": "new"}]
    assert plan["added"] == ["extra"]
    same = sync_plan(["x", "y"], ["x", "y"])
    assert same["equal"] is True
    assert same["changed"] == []


def test_cli(tmp_path, capsys):
    local = tmp_path / "local.txt"
    remote = tmp_path / "remote.txt"
    local.write_text("a\nb\n")
    remote.write_text("a\nc\n")
    assert main(["diff", str(local), str(remote), "--json"]) == 0
    assert '"changed"' in capsys.readouterr().out
