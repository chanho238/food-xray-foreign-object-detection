"""Workflow safety: wrong-version execution and unproven resume are material risks."""
import json
from pathlib import Path
import pytest
from experiments import reproduce12 as R
from experiments import reproduction_entry as E


def test_full_calls_only_current_pipeline(monkeypatch):
    calls = []
    monkeypatch.setattr(E.sys, 'argv', ['run_all.py', 'full', '--plan'])
    monkeypatch.setattr(E, 'call', lambda *args: calls.append(args))
    E.main()
    assert calls == [('-m', 'experiments.reproduce12', '--mode', 'full', '--plan')]
    assert 'calibrate12' in R.STAGES and 'completed_contract12' in R.STAGES
    assert 'predict12' in R.STAGES and 'repeat12' in R.STAGES


def test_reference_mode_cannot_be_confused_with_training(monkeypatch):
    calls = []
    monkeypatch.setattr(E.sys, 'argv', ['run_all.py', 'integration12'])
    monkeypatch.setattr(E, 'call', lambda *args: calls.append(args))
    E.main()
    assert calls == [('-m', 'experiments.reproduce12', '--mode', 'reference')]


def test_resume_outside_owned_outputs_is_rejected(monkeypatch):
    monkeypatch.setattr(R, 'BASE', R.ROOT / 'outputs/owned')
    with pytest.raises(ValueError):
        R.validate_resume(R.ROOT / 'original_submission')


def test_resume_rejects_completed_weight_tampering(monkeypatch):
    base = R.ROOT / 'outputs/owned'
    run = base / 'run'
    records = {'REPRODUCTION_LOCK.json': {'inputs': {}, 'environment': {}},
               'STATUS.json': {'completed_artifacts': {'weight.pt': 'original_hash'}}}
    monkeypatch.setattr(R, 'read', lambda p: records[Path(p).name])
    monkeypatch.setattr(R, 'sha', lambda p: 'changed_hash')
    monkeypatch.setattr(R, 'BASE', base)
    monkeypatch.setattr(R, 'input_seal', lambda: {})
    monkeypatch.setattr(R, 'environment', lambda: {})
    with pytest.raises(RuntimeError, match='Completed artifact changed'):
        R.validate_resume(run)


def test_selection_does_not_carry_historical_pass_to_new_weights():
    sel = R.fixed_selection()
    assert sel['policy_selection_executed'] is False
    assert all('final_validation_passed' not in v for v in sel['profiles'].values())
    assert {v['policy']['id'] for v in sel['profiles'].values()} == {'P2_bundle_6'}
