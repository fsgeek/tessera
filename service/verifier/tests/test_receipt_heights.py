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
