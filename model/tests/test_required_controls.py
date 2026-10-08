"""Negative-control manipulations preserve untouched GT/object pixels and never replace original TXT."""
import numpy as np

from experiments import lib as L
from experiments.e2_predict import Synth
from experiments.extra_controls import make


def test_removed_sham_and_context_are_distinct_and_original_unchanged():
    syn=Synth('dfl_src12');s=sorted(L.targets('dfl_src12'))[0];B=syn.base(s)
    p=L.XC.label_path(L.CFG,s);before=L.X.sha256_file(p)
    removed,rg,rd=make(syn,s,'R2h_removed')
    sham,sg,sd=make(syn,s,'R2i_sham')
    context,cg,cd=make(syn,s,'R2j_object_only')
    assert rg==[] and len(rd['original_centres'])==len(B['gt'])
    assert sg==cg==B['gt'] and sd['sham_windows']>0
    assert not np.array_equal(L.gray(removed),B['g8'])
    assert not np.array_equal(L.gray(sham),B['g8'])
    assert not np.array_equal(L.gray(context),B['g8'])
    for bx in B['bx']:
        x0,y0,x1,y1=map(int,bx)
        assert np.array_equal(L.gray(sham)[y0:y1,x0:x1],B['g8'][y0:y1,x0:x1])
        assert np.array_equal(L.gray(context)[y0:y1,x0:x1],B['g8'][y0:y1,x0:x1])
    assert before==L.X.sha256_file(p)
