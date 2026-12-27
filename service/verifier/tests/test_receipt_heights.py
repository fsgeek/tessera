import hashlib, importlib.util, json, pathlib
import pytest
s = importlib.util.spec_from_file_location("rh", pathlib.Path(__file__).resolve().parents[3] / "scripts/receipt-heights.py")
rh = importlib.util.module_from_spec(s); s.loader.exec_module(rh)
D = lambda b: hashlib.sha256(hashlib.sha256(b).digest()).digest()


def chain(start, n, prev=b"\0" * 32):
    out = {}
    for i in range(n):
        h = b"\1\0\0\0" + prev + bytes([i]) * 44; out[str(start + i)] = h.hex(); prev = D(h)
    return out


def rec(headers, layers=1): return json.dumps({"layers": [{"headers": headers}] * layers}).encode()


def test_runs():
    a, b = chain(975705, 6), chain(981698, 6)
    ids = [D(bytes.fromhex(x))[::-1].hex() for x in (a["975705"], b["981698"])]
    assert rh.runs(rec({**b, **a})) == "975705-975710:%s,981698-981703:%s" % tuple(ids)


@pytest.mark.parametrize("bad", [
    rec({}), rec(chain(975705, 6), 2), rec(["975705"]), rec({"975705": "00"}), rec({"x": "00" * 80}),
    rec({**chain(975705, 3), "975708": "11" * 80}), b'{"layers":[{"headers":{}}],"layers":[]}'])
def test_refuses(bad):
    with pytest.raises(Exception): rh.runs(bad)


def test_damaged_file_is_not_touched(tmp_path):
    f = tmp_path / "h.tsv"; f.write_text(rh.HEAD + "\n" + "a" * 64 + "\n")
    with pytest.raises(SystemExit): rh.main("none", f)
    assert f.read_text().endswith("a" * 64 + "\n")


I = "0" * 64


@pytest.mark.parametrize("runs,ok", [
    ("975705-975710:" + I, True), ("975705-975710:%s,981698-981703:%s" % (I, I), True), ("981000-980999:" + I, False),
    ("981698-981703:%s,975705-975710:%s" % (I, I), False), ("975705-975710:%s,975710-975711:%s" % (I, I), False), ("1000000-9999999:" + I, False)])
def test_sound(runs, ok):
    assert rh.sound("\t".join(("a" * 64, "b" * 64, "2026-12-26T16:37:06+00:00", runs))) is ok


def test_kept_row_must_match_and_reports_must_exist(tmp_path, monkeypatch, capsys):
    b = rec(chain(975705, 6)); d = hashlib.sha256(b).hexdigest(); key = "result/%s/%s.json" % ("b" * 64, d)
    def fake(*a):
        if a[0] == "list-objects-v2": return json.dumps({"Contents": [{"Key": key, "LastModified": "2026-12-26T16:37:06+00:00"}]})
        pathlib.Path(a[-1]).write_bytes(b)
    monkeypatch.setattr(rh, "aws", fake); f = tmp_path / "h.tsv"
    assert rh.main("x", f) == 0 and rh.main("x", f) == 0 and len(f.read_text().splitlines()) == 2
    assert rh.main("x", f, str(tmp_path / "none")) == 1 and "no daily report" in capsys.readouterr().err
    f.write_text(f.read_text().replace("975705-975710", "975705-975709"))
    assert rh.main("x", f) == 1 and "differs from the receipt" in capsys.readouterr().err
