"""Meaningful regression tests for GT transforms, correspondence and provenance boundaries."""
import numpy as np
import pytest

from experiments import lib as L
from experiments.e3_score import boxshift, pairs


def test_shift_inverse_preserves_detection_centers():
    b=[[.1,.2,.15,.3,.9]]
    forward=boxshift(b,-3,2,352,332)
    inverse=boxshift(forward,3,-2,352,332)
    assert np.max(np.abs(np.array(inverse)-np.array(b))) < 1e-12


def test_correspondence_does_not_reuse_a_prediction():
    a=[[.1,.1,.12,.12,.9],[.101,.101,.121,.121,.8]]
    b=[[.1,.1,.12,.12,.9]]
    result,missing,extra=pairs(a,b,352,332,3)
    assert len(result)==1 and missing==1 and extra==0


def test_evaluation_label_read_is_blocked():
    with pytest.raises(RuntimeError,match='Evaluation labels'):
        L.gt(L.XC.test_stems(L.CFG)[0])


def test_missed_objects_remain_in_denominator():
    truth=[[.1,.1,.12,.12],[.5,.5,.52,.52]]
    r=L.image_eval([[.1,.1,.12,.12,.9]],truth,352,332)
    m=L.detection_metrics({'sample':r})
    assert m['FN']==1 and m['R3']==.5 and m['matched8_rate']==.5 and m['miss_or_err_gt3px']==.5


def test_accept_zero_is_na_not_zero_conditional_risk():
    r=L.image_eval([],[[.1,.1,.12,.12]],352,332)
    d=L.decision_metrics({'sample':'FULL_REINSPECTION'},{'sample':r})
    assert d['conditional_risk']=='N/A' and d['coverage']==0 and d['accepted_detection']=='N/A'
