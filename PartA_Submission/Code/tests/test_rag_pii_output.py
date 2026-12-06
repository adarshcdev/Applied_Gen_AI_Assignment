"""Output PII guard: PII copied from documents is masked; citations and ordinary numbers are left alone."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from guardrails.output_checks import redact_pii  # noqa: E402


def test_masks_email_and_aws_key_keeps_citation():
    ok, _, d = redact_pii("Send it to cyberframework@nist.gov or rotate AKIAIOSFODNN7EXAMPLE [nist_NIST.CSWP.29 p.2].")
    assert ok and d["types"] == ["aws_access_key", "email"]
    assert "@" not in d["text"] and "AKIA" not in d["text"] and "[nist_NIST.CSWP.29 p.2]" in d["text"]


def test_luhn_invalid_number_and_doc_ids_untouched():
    text = "NIST SP 800-53r5 control AC-2 [nist_NIST.SP.800-190 p.31]; order 1234 5678 9012 3456."
    assert redact_pii(text)[2] == {"types": [], "text": text}
