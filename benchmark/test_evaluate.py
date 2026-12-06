"""Tests for the MAGO Benchmark scorer (benchmark/evaluate.py).

Run: python3 -m pytest benchmark/test_evaluate.py
(Uses the venv from apps/api, or any pytest. evaluate.py is import-safe since
the 2026-12-06 audit added the __main__ guard.)

The xfail tests are NOT weakened tests: they pin, in executable form, the
scorer weaknesses proven in AUDIT_REPORT.md (MAGO-AUD-010). They are expected
to fail against the current keyword formula. If the scorer is ever replaced,
remove the xfail markers and re-baseline every published score.
"""
import os, sys
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaluate import score_answer


def test_basic_pass_and_fail():
    assert score_answer("The capital is Tunis.", ["tunis"]) == "pass"
    assert score_answer("The capital is Algiers.", ["tunis"]) == "fail"


def test_manual_when_no_keywords():
    assert score_answer("anything", []) == "manual"
    assert score_answer("anything", [""]) == "manual"  # seed data uses [""] for manual items


def test_case_insensitive():
    assert score_answer("TUNIS", ["tunis"]) == "pass"


@pytest.mark.xfail(reason="MAGO-AUD-010: substring match — wrong answer 'x equals 18' passes Q041 (keyword '8')", strict=True)
def test_substring_numeric_false_positive():
    assert score_answer("x equals 18, not the number you want.", ["8"]) == "fail"


@pytest.mark.xfail(reason="MAGO-AUD-010: echo — an 'I don't know' answer repeating the question word passes Q001", strict=True)
def test_echo_false_positive():
    assert score_answer("برشا؟ ما نعرفش شنو معناها كلمة برشا.", ["كثير", "برشا"]) == "fail"


@pytest.mark.xfail(reason="MAGO-AUD-010: synonym lists scored as AND-ish — a correct single-form answer fails Q043", strict=True)
def test_synonym_single_form_false_negative():
    assert score_answer("The ball costs 0.05.", ["0.05", "5 cents", "five cents"]) == "pass"


@pytest.mark.xfail(reason="MAGO-AUD-010: synonym lists scored as AND-ish — a correct single-form answer fails Q010", strict=True)
def test_synonym_single_form_false_negative_2():
    assert score_answer("It is the Zitouna mosque-university.", ["zitouna", "ez-zitouna", "zaytuna"]) == "pass"
