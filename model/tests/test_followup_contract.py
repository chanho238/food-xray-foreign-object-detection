import json
import numpy as np
import pytest
from experiments.followup import common as F
import uuid

@pytest.fixture
def tmp_path():
    # Retain small test artifacts inside the authorized workspace; do not enumerate host temp directories.
    p=F.OUT/'test_scratch'/uuid.uuid4().hex;p.mkdir(parents=True)
    return p

def test_incomplete_cache_not_read_and_stale_completed_cache_rejected(tmp_path):
    p=tmp_path/'result.json';p.write_text('{}',encoding='utf8')
    assert F.read_done(p) is None
    F.publish(p,{'image':[1,2,3]},{'version':'one'})
    assert F.read_done(p,{'version':'one'})=={'image':[1,2,3]}
    with pytest.raises(RuntimeError):F.read_done(p,{'version':'two'})
    p.write_text('{}',encoding='utf8')
    with pytest.raises(RuntimeError):F.read_done(p)

def test_inverse_flip_preserves_geometry_without_gt():
    b=[[.1,.2,.3,.6,.9]]
    for view in ('base','hflip','vflip','hvflip'):
        assert np.allclose(F.view_inverse(F.view_inverse(b,view),view),b,atol=1e-15)

def test_completed_cache_cannot_be_overwritten(tmp_path):
    p=tmp_path/'result.json';F.publish(p,{'x':1},{'a':1})
    with pytest.raises(RuntimeError):F.publish(p,{'x':2},{'a':1})
    assert F.read_done(p)=={'x':1}
