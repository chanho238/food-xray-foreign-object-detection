"""Safety regression tests for the XGD-1.1.0 decision rules (python -m pytest -q tests).

Each test reproduces a failure path reported by the independent review (XGD_모델_독립평가_20261005.md §8) or required by the revision
specification, and documents how XGD-1.0.0 behaved where that is relevant. No detector is needed (pure decision / risk functions).
"""
import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import xgd_analyzer as X   # noqa: E402
from src import xgd_config as XC    # noqa: E402

CFG = XC.load()
CRC = CFG["crc"]
QG = CFG["quality_gate"]
SP = CFG["scale_policy"]


def calib(grade="QUALIFIED", n=100, lam=0.5):
    return {"N": n, "lambda": lam, "grade": grade}


# ------------------------------------------------------------------ 1. operating grade is enforced (review §8 row 1)
def test_unqualified_device_with_high_trust_is_full():
    d, why, env = X.decide("NORMAL", calib("UNQUALIFIED"), 0.9, 3, CRC)
    assert d == "FULL_REINSPECTION" and not env and any("UNQUALIFIED" in r for r in why)
    # XGD-1.0.0 accepted this case (documented reproduction of the bug)
    assert X.decide_v1_0("NORMAL", calib("UNQUALIFIED"), 0.9, CRC)[0] == "ACCEPT"


def test_review_grade_never_accepts():
    d, why, env = X.decide("NORMAL", calib("REVIEW"), 0.99, 3, CRC)
    assert d == "REVIEW" and any("REVIEW" in r for r in why)


@pytest.mark.parametrize("bad", [None, "", "QUALIFIED within envelope (device-conditional)", "qualified", "UNQUALIFIED (full reinspection)", 1])
def test_unknown_or_text_grade_is_not_qualified(bad):
    # 'UNQUALIFIED...' contains 'QUALIFIED' as a substring; only the exact enum value counts
    assert X.decide("NORMAL", calib(bad), 0.9, 3, CRC)[0] == "FULL_REINSPECTION"


def test_unregistered_device_is_full():
    assert X.decide("NORMAL", None, 0.9, 3, CRC)[0] == "FULL_REINSPECTION"


def test_qualified_inside_envelope_accepts():
    d, why, env = X.decide("NORMAL", calib(), 0.9, 3, CRC)
    assert d == "ACCEPT" and env


def test_small_calibration_is_full():
    assert X.decide("NORMAL", calib(n=CRC["min_calibration"] - 1), 0.9, 3, CRC)[0] == "FULL_REINSPECTION"


# ------------------------------------------------------------------ 2. scale envelope (review §8 row 2)
def scale(w, h, rng, mode="x8", fixed=None):
    sc = X.scale_policy(w, h, {"min_ratio": rng[0], "max_ratio": rng[1]}, SP, mode, fixed)
    return sc, X.scale_envelope(sc, SP)[0]


SRC12 = (960 / 352, 960 / 332)        # dfl_src12 training letterbox ratios (1·2호기)
SRC3_2 = (960 / 576, 960 / 332)       # dfl_src3_2 (3호기 + 2호기)


def test_x8_upscale_of_3hogi_passes_despite_32px_rounding():
    sc, ok = scale(576, 444, SRC12)
    assert sc["imgsz"] == 1568 and sc["effective_scale"] < SRC12[0] and ok


@pytest.mark.parametrize("mode,fixed", [("fixed", 1.0), ("fixed", 1.5 * SRC12[0]), ("native", None)])
def test_forced_diagnostic_scales_outside_range_are_blocked(mode, fixed):
    sc, ok = scale(576, 444, SRC12, mode, fixed)
    assert not ok and not sc["mode"] == "x8"
    assert X.decide("NORMAL", calib(), 0.9, 3, CRC, scale_ok=ok)[0] == "FULL_REINSPECTION"


@pytest.mark.parametrize("w,h,rng", [(316, 332, SRC12), (352, 332, SRC12), (316, 332, SRC3_2), (352, 332, SRC3_2)])
def test_native_resolution_inside_training_range_passes(w, h, rng):
    sc, ok = scale(w, h, rng)
    assert sc["imgsz"] == 960 and ok


def test_magnification_above_range_is_blocked():
    sc, ok = scale(200, 200, SRC12)            # 960/200 = 4.8 > max / 0.95; X8 never downscales
    assert sc["imgsz"] == 960 and not ok


# ------------------------------------------------------------------ 3. CRC ties (review §8 row 3)
def test_crc_tied_trust_counterexample():
    trust, fail = [0.9] * 25, [0] * 20 + [1] * 5
    lam, bound = X.crc_lambda(trust, fail, 0.05)
    assert math.isinf(lam) and bound is None              # accepting the block would give (5+1)/26 = 23.1 %
    lam1, bound1 = X.crc_lambda_v1_0(trust, fail, 0.05)   # 1.0.0 reported 1/26 = 3.85 % while accepting all 25
    assert lam1 == 0.9 and abs(bound1 - 1 / 26) < 1e-12


def test_crc_bound_is_risk_of_the_set_actually_accepted():
    rng = np.random.default_rng(0)
    trust = np.round(rng.random(200), 1)                  # heavy ties
    fail = (rng.random(200) < 0.03).astype(int)
    lam, bound = X.crc_lambda(trust, fail, 0.05)
    if not math.isinf(lam):
        acc = trust >= lam
        assert abs(bound - (fail[acc].sum() + 1) / 201) < 1e-12 and bound <= 0.05


def test_crc_equals_1_0_without_ties():
    rng = np.random.default_rng(1)
    for _ in range(50):
        trust, fail = rng.random(100), (rng.random(100) < 0.05).astype(int)
        assert X.crc_lambda(trust, fail, 0.05) == X.crc_lambda_v1_0(trust, fail, 0.05)


def test_ltt_uses_the_accepted_block():
    trust = [0.9] * 30 + list(np.linspace(0.1, 0.5, 70))
    fail = [0] * 25 + [1] * 5 + [0] * 70
    lam = X.ltt_lambda(trust, fail, 0.05, 0.10)
    acc = np.asarray(trust) >= lam
    assert math.isinf(lam) or np.asarray(fail)[acc].mean() <= 0.10


# ------------------------------------------------------------------ 4. zero detections (review §8 row 4)
def test_zero_detections_never_auto_confirmed_even_if_lambda_is_zero():
    d, why, env = X.decide("NORMAL", calib(lam=0.0), 0.0, 0, CRC)
    assert d == "REVIEW" and any("검출 0개" in r for r in why)


# ------------------------------------------------------------------ 5. malformed inputs never reach a normal state (spec §3.5)
def test_nan_quality_signal_is_full():
    ref = {"Q2": {"loc": -3.0, "scale": 0.05}, "Q4": {"loc": 0.0, "scale": 0.01}}
    assert X.quality_state({"Q2": float("nan"), "Q4": 0.0}, ref, QG)[0] == "FULL_REINSPECTION"
    assert X.quality_state({"Q2": -3.0, "Q4": float("inf")}, ref, QG)[0] == "FULL_REINSPECTION"
    assert X.quality_state_v1_0({"Q2": float("nan"), "Q4": 0.0}, ref, QG)[0] == "NORMAL"   # 1.0.0 fell through to NORMAL


def test_missing_or_invalid_reference_is_full():
    assert X.quality_state({"Q2": -3.0, "Q4": 0.0}, {"Q2": {"loc": -3.0, "scale": 0.0}, "Q4": {"loc": 0.0, "scale": 0.01}}, QG)[0] == "FULL_REINSPECTION"
    assert X.quality_state({"Q2": -3.0, "Q4": 0.0}, {"Q2": {"loc": -3.0}}, QG)[0] == "FULL_REINSPECTION"


@pytest.mark.parametrize("img", [None, np.zeros((10, 10), np.uint8), np.zeros((10, 10, 3), np.float32), np.zeros((0, 0, 3), np.uint8)])
def test_malformed_image_is_a_problem(img):
    assert X.input_problems(img, "3호기")


@pytest.mark.parametrize("cid", [None, "", "  "])
def test_missing_calibration_id_is_a_problem(cid):
    assert X.input_problems(np.zeros((10, 10, 3), np.uint8), cid)


def test_non_finite_trust_signals_boxes_are_problems_and_full():
    img = np.zeros((10, 10, 3), np.uint8)
    p = X.input_problems(img, "3호기", {"Q2": float("nan"), "Q4": 0.0}, [[0.1, 0.1, 0.2, float("inf"), 0.9]], float("nan"))
    assert len(p) == 3
    assert X.decide("NORMAL", calib(), float("nan"), 3, CRC, input_problems=p)[0] == "FULL_REINSPECTION"


def test_incompatible_calibration_is_full():
    assert X.decide("NORMAL", calib(), 0.9, 3, CRC, compatible=False)[0] == "FULL_REINSPECTION"


@pytest.mark.parametrize("lam", [float("nan"), None, "0.5"])
def test_invalid_lambda_is_full(lam):
    assert X.decide("NORMAL", calib(lam=lam), 0.9, 3, CRC)[0] == "FULL_REINSPECTION"


def test_infinite_lambda_means_review():
    assert X.decide("NORMAL", calib(lam=math.inf), 0.99, 3, CRC)[0] == "REVIEW"


# ------------------------------------------------------------------ priority: FULL conditions beat REVIEW conditions, all reasons reported
def test_full_beats_review_and_reasons_are_listed():
    d, why, env = X.decide("REVIEW", calib("REVIEW", lam=math.inf), 0.0, 0, CRC, scale_ok=False, scale_reason="scale out")
    assert d == "FULL_REINSPECTION" and "scale out" in why and not env


def test_compatibility_signature_tracks_model_and_definitions():
    a = X.compatibility_signature(CFG, "abc")
    assert a == X.compatibility_signature(CFG, "abc") and a != X.compatibility_signature(CFG, "abd")
    import copy
    c2 = copy.deepcopy(CFG)
    c2["detector"]["decision_threshold"] = 0.3
    assert X.compatibility_signature(c2, "abc") != a


@pytest.mark.parametrize("state", [None, "UNKNOWN", "normal"])
def test_unknown_quality_state_is_full(state):
    assert X.decide(state, calib(), 0.9, 3, CRC)[0] == "FULL_REINSPECTION"


@pytest.mark.parametrize("value", [None, float("nan"), float("inf"), -0.1, 1.1])
def test_invalid_trust_is_full_without_external_validator(value):
    assert X.decide("NORMAL", calib(), value, 3, CRC)[0] == "FULL_REINSPECTION"


@pytest.mark.parametrize("lam", [-1.0, -float("inf"), True])
def test_negative_or_boolean_lambda_is_full(lam):
    assert X.decide("NORMAL", calib(lam=lam), 0.9, 3, CRC)[0] == "FULL_REINSPECTION"


@pytest.mark.parametrize("n", [None, -1, 2.5, True])
def test_invalid_detection_count_is_full(n):
    assert X.decide("NORMAL", calib(), 0.9, n, CRC)[0] == "FULL_REINSPECTION"


@pytest.mark.parametrize("b", [[], [0.1], [0.3, 0.1, 0.2, 0.2, 0.9], [0.1, 0.1, 0.2, 0.2, 1.1]])
def test_malformed_detection_is_invalid(b):
    assert X.input_problems(np.zeros((10, 10, 3), np.uint8), "3호기", boxes=[b])
