"""New malformed signal/signature paths must fail safely before any detector is invoked."""
import numpy as np
from experiments.followup import policy as P
from src.followup_analyzer import FollowupAnalyzer

def test_missing_or_nonfinite_quality_cannot_be_normal_or_crash():
    pkg={'reference':{'Q2':{'loc':0.,'scale':1.},'Q4':{'loc':0.,'scale':1.}}}
    rec={'trust':.99,'n_det':3}
    for bad in (None,float('nan'),float('inf')):
        d,reason,z=P.decision(pkg,17,{'Q2':0.,'Q4':bad},rec,False,P.default(),352,332)
        assert d=='FULL_REINSPECTION' and reason

def test_stale_calibration_stops_before_model_prediction():
    an=FollowupAnalyzer.__new__(FollowupAnalyzer);an.compatible=False
    an.config={'version':'XGD-1.2-candidate'};an.actual_signature='new';an.profile='dfl_src12';an.seed=17;an.family='dfl'
    an.model=lambda *args: (_ for _ in ()).throw(AssertionError('detector must not run with stale calibration'))
    r=an.analyze(image=np.zeros((10,10,3),dtype=np.uint8),metadata={'calibration_id':'3호기'})
    assert r['decision']=='FULL_REINSPECTION' and r['product_pass_certified'] is False
