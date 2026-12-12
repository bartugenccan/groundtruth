from groundtruth.gate import check, fingerprint

BASE = {"recall@10": {"fixed": 0.5, "structure": 0.5}}


def latest(fixed=0.5, structure=0.5, fp="abc"):
    return {"fingerprint": fp, "recall@10": {"fixed": fixed, "structure": structure}}


def test_green_when_unchanged():
    assert check(latest(), BASE, "abc") == []


def test_drop_of_exactly_one_point_passes_more_fails():
    assert check(latest(fixed=0.49), BASE, "abc") == []
    assert len(check(latest(fixed=0.489), BASE, "abc")) == 1


def test_improvement_passes():
    assert check(latest(structure=0.9), BASE, "abc") == []


def test_stale_fingerprint_fails_even_with_good_numbers():
    assert "not produced by this code" in check(latest(fp="old"), BASE, "new")[0]


def test_missing_strategy_fails():
    assert check({"fingerprint": "abc", "recall@10": {"fixed": 0.5}}, BASE, "abc")


def test_fingerprint_follows_matching_files_only(tmp_path):
    (tmp_path / "a.py").write_text("x = 1\n")
    (tmp_path / "README.md").write_text("one")
    before = fingerprint(tmp_path, ["*.py"])
    (tmp_path / "README.md").write_text("two")
    assert fingerprint(tmp_path, ["*.py"]) == before
    (tmp_path / "a.py").write_text("x = 2\n")
    assert fingerprint(tmp_path, ["*.py"]) != before


def test_fingerprint_ignores_line_endings(tmp_path):
    (tmp_path / "a.py").write_bytes(b"x = 1\n")
    unix = fingerprint(tmp_path, ["*.py"])
    (tmp_path / "a.py").write_bytes(b"x = 1\r\n")
    assert fingerprint(tmp_path, ["*.py"]) == unix
