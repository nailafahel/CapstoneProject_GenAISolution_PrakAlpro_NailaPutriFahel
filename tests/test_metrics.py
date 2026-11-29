import pytest

from cost import cost_usd, monthly_estimate
from eval.metrics import cites_source, is_refusal, keyword_coverage, long_code_lines, token_f1


def test_token_f1():
    assert token_f1("indeks array dimulai dari nol", "indeks array dimulai dari nol")["f1"] == pytest.approx(1.0)
    assert token_f1("kucing", "anjing")["f1"] == 0.0


def test_keyword_coverage_dengan_alternatif():
    assert keyword_coverage("do-while minimal sekali", "do-while|do while;minimal") == 1.0
    assert keyword_coverage("while saja", "do-while|do while;minimal") == 0.0
    assert keyword_coverage("apa saja", "") is None


def test_long_code_lines():
    text = "a\n```cpp\nint a;\n\nint b;\n```\n```\nx;\n```"
    assert long_code_lines(text) == 2
    assert long_code_lines("tanpa kode") == 0


def test_penolakan_dan_sumber():
    assert is_refusal("Topik ini tidak dibahas di modul.")
    assert cites_source("Sumber: [1] Modul 04 Praktikum")


def test_biaya():
    assert cost_usd(1_000_000, 1_000_000) == pytest.approx(0.75)
    est = monthly_estimate(2000, 400, praktikan=40, tanya_per_minggu=5)
    assert est["pertanyaan_per_bulan"] == 860
    assert est["biaya_usd"] > 0
