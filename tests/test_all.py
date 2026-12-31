import json, sys
sys.path[:0] = ["src", "app"]
import pytest, train, triage

DATA = train.load("data/tickets.csv")
NOTE = {"summary": "User was charged twice.", "urgency": "high", "next_step": "Check payments."}

def test_good_model_passes_gate():
    _, score = train.train(*DATA)
    print("macro_f1", score); assert score >= 0.8

def test_bad_model_fails_gate():
    _, score = train.train(*DATA, shuffle_labels=True)
    print("macro_f1", score); assert score < 0.8

def test_pii_masked():
    out = triage.mask_regex("mail a.b@x.com, phone +94 77 123 4567, NIC 991234567V, at 6.9271, 79.8612")
    for tag in ("EMAIL", "PHONE", "NIC", "COORDS"):
        assert f"[{tag}]" in out

def test_valid_output():
    assert triage.validate(json.dumps(NOTE))["urgency"] == "high"

@pytest.mark.parametrize("bad", ["not json", json.dumps({**NOTE, "urgency": "now"}),
    json.dumps({**NOTE, "next_step": "Visit http://evil.example"}), json.dumps({**NOTE, "summary": "Call +94771234567"})])
def test_unsafe_output_rejected(bad):
    with pytest.raises(ValueError):
        triage.validate(bad)

def test_dependency_failure_is_safe(monkeypatch):
    def boom(*a): raise TimeoutError("down")
    monkeypatch.setattr(triage, "classify", boom)
    monkeypatch.setattr(triage, "mask", boom)
    r = triage.triage("hello")
    assert r["team"] == "manual-triage" and r["note"] is None and r["needs_manual_review"]
