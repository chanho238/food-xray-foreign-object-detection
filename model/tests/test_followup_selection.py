"""Tests are independent rule cases, not copied candidate predictions or GT-count inference."""
import math
from experiments.followup import selection as S,policy as P
from experiments.followup.diagnostics import nominal_ltt

def metrics(r=.98,f=.98,fp=.01):
    return {'per_seed':{str(s):{'R3':r,'F13':f,'FP_per_image3':fp} for s in (17,29,43)}}

def test_clean_gate_rejects_mean_improvement_hiding_worst_seed_collapse():
    base=metrics();candidate=metrics(.99,.99,.01);candidate['per_seed']['43']['R3']=.94
    assert 'worst seed R3 loss > .01' in S.clean_gate(base,candidate)

def test_clean_gate_never_trades_false_positives_for_conditional_localization():
    assert 'FP/image increase > .02' in S.clean_gate(metrics(),metrics(.99,.99,.04))

def test_union_median_uses_center_and_size_not_coordinatewise_corners():
    b=P.median_box([[0,0,4,2,.5],[1,0,3,4,.8],[0,1,8,3,.6]])
    # Centers (2,1),(2,2),(4,2) -> median (2,2); median width/height (4,2).
    assert b==[0.,1.,4.,3.,.6]

def test_call_count_deduplicates_overlapping_views_and_counts_seed_trigger():
    views={v:[[.1,.1,.2,.2,.9]] for v in ('base','hflip','vflip','hvflip','sm32','sp32')}
    cfg={**P.default(),'localization':'flip_median','safety':'view'}
    assert P.process(views,[],None,100,100,cfg)[2]['model_calls']==6
    cfg={**P.default(),'localization':'triggered_union'}
    assert P.process(views,[views['base'],views['base']],None,100,100,cfg)[2]['model_calls']==3

def test_zero_accepted_ltt_never_passes_and_uses_actual_accepted_count():
    r=nominal_ltt([.8,.9],[0,0],[1.],.05)
    assert r['rows'][0]['n_accept']==0 and r['rows'][0]['conditional_risk'] is None
    assert r['bonferroni_passed']==[] and r['fixed_sequence']['stopped_at']==0
    assert math.ceil(math.log(.1/10)/math.log(.95))==90
