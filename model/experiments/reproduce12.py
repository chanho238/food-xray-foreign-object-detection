"""Isolated reproduction of FIXED XGD-1.2: 12 weights, recalibration, runtime.
Full trains from COCO; reference copies submitted weights for integration only.
No policy selection, evaluation TXT access, or historical output overwrite.
"""
import argparse
import csv
import datetime as dt
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'outputs/reproduction12'
PROFILES = ('dfl_src12', 'dfl_src3_2')
SEEDS = (17, 29, 43)
STAGES = ('prepare', 'train', 'seal_predictions', 'collect', 'calibrate12',
          'completed_contract12', 'predict12', 'repeat12')


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda: f.read(1024 * 1024), b''):
            h.update(b)
    return h.hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf8')
    os.replace(temp, path)


def files_under(root):
    return [p for p in Path(root).rglob('*') if p.is_file() and
            '__pycache__' not in p.parts and p.suffix not in ('.pyc', '.cache')]


def copy_tree(source, destination):
    for p in files_under(source):
        target = Path(destination) / p.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, target)


def environment():
    packages = ('torch', 'torchvision', 'ultralytics', 'numpy', 'scipy', 'opencv-python', 'PyYAML')
    return {'python': list(sys.version_info[:3]),
            'packages': {p: importlib.metadata.version(p) for p in packages}}


def input_seal():
    paths = [ROOT / p for p in ('config.yaml', 'requirements.txt', 'run_all.py')]
    for directory in ('src', 'experiments', 'tools', 'data/raw', 'data/labels_orig', 'data/initial', 'data/models'):
        paths.extend(files_under(ROOT / directory))
    paths.extend(p for p in (ROOT / 'data').glob('*') if p.is_file() and p.suffix != '.cache')
    paths.extend(ROOT / p for p in ('docs/PREREG_FOLLOWUP.md', 'weights/MANIFEST.json',
                                   'outputs/followup/deployment/CONFIG.json'))
    return {p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(set(paths))}


def fixed_selection():
    cfg = read(ROOT / 'outputs/followup/deployment/CONFIG.json')
    assert cfg['version'] == 'XGD-1.2.0'
    for prof in PROFILES:
        item = cfg['profiles'][prof]
        assert item['family'] == 'dfl'
        assert item['policy']['safety'] == 'bundle' and item['policy']['radius'] == 6.0
    # Historical validation flags describe the submitted weights, not newly trained ones.
    profiles = {p: {'family': cfg['profiles'][p]['family'],
                    'policy': cfg['profiles'][p]['policy'],
                    'policy_origin': 'fixed submitted XGD-1.2; no new selection',
                    'prior_exposure': 'development already used; not independent qualification'} for p in PROFILES}
    return {'profiles': profiles, 'policy_selection_executed': False,
            'origin_config_sha256': sha(ROOT / 'outputs/followup/deployment/CONFIG.json')}


def validate_resume(run):
    run = Path(run).resolve()
    if not run.is_relative_to(BASE.resolve()) or run == BASE.resolve():
        raise ValueError('Resume directory must be inside outputs/reproduction12/')
    lock = read(run / 'REPRODUCTION_LOCK.json')
    if input_seal() != lock['inputs'] or environment() != lock['environment']:
        raise RuntimeError('Source/input/environment changed; sealed run cannot resume')
    for rel, digest in lock['inputs'].items():
        if rel.startswith(('outputs/', 'weights/')):
            continue
        if sha(run / 'runtime' / rel) != digest:
            raise RuntimeError('Capsule source/input changed: ' + rel)
    status = read(run / 'STATUS.json')
    for rel, digest in status.get('completed_artifacts', {}).items():
        if sha(run / rel) != digest:
            raise RuntimeError('Completed artifact changed: ' + rel)
    return run, lock, status


def create_run(mode):
    selection = fixed_selection()
    run = BASE / (mode + '_' + dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    run.mkdir(parents=True, exist_ok=False)
    capsule = run / 'runtime'
    for folder in ('src', 'experiments', 'tools', 'docs', 'data/raw', 'data/labels_orig', 'data/initial', 'data/models'):
        copy_tree(ROOT / folder, capsule / folder)
    for p in (ROOT / 'data').glob('*'):
        if p.is_file() and p.suffix != '.cache':
            target = capsule / 'data' / p.name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, target)
    for name in ('config.yaml', 'requirements.txt', 'run_all.py'):
        shutil.copyfile(ROOT / name, capsule / name)
    write(capsule / 'REPRODUCTION_SELECTION.json', selection)
    lock = {'version': 'XGD-1.2.0', 'mode': mode, 'inputs': input_seal(),
            'environment': environment(), 'selection': selection,
            'budget': {'models': 12, 'epochs_per_model': 40, 'input': 960, 'batch': 4,
                       'seeds': list(SEEDS), 'profiles': list(PROFILES)},
            'stages': list(STAGES), 'evaluation79_GT_reads': 0, 'policy_search': False,
            'checkpoint_rule': 'last; no best-epoch selection',
            'claim': 'pipeline reproduction; not independent generalization evidence'}
    write(run / 'REPRODUCTION_LOCK.json', lock)
    status = {'status': 'READY', 'mode': mode, 'completed_stages': [], 'completed_artifacts': {},
              'new_model_training_executed': False, 'evaluation79_GT_reads': 0}
    write(run / 'STATUS.json', status)
    return run, lock, status


def worker_train(mode):
    from src import train_dfl as T, xgd_config as XC
    from experiments import train_controls as TC
    from experiments.followup import common as F
    capsule = Path.cwd()
    for family in ('dfl', 'v3only'):
        for prof in PROFILES:
            for seed in SEEDS:
                dest = F.checkpoint(family, prof, seed)
                mark = capsule / f'outputs/reproduction_receipts/{family}_{prof}_{seed}.json'
                if mark.exists():
                    record = read(mark)
                    if sha(dest) != record['sha256']:
                        raise RuntimeError('Completed model changed')
                    continue
                if dest.exists():
                    raise RuntimeError('Unsealed existing weight; no adoption/overwrite')
                if mode == 'reference':
                    source = Path(os.environ['XGD12_REFERENCE_ROOT']) / dest.relative_to(capsule)
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(source, dest)
                    record = {'family': family, 'profile': prof, 'seed': seed, 'sha256': sha(dest),
                              'retrained': False, 'reference_only': True, 'source_sha256': sha(source)}
                else:
                    cfg = XC.load() if family == 'dfl' else TC.control_config('v3only')
                    if family == 'dfl':
                        cfg['_artifacts'] = capsule / 'outputs/reproduction_training/dfl'
                    folder = cfg['_artifacts'] / 'retrain' / f'{prof}_s{seed}'
                    last = folder / 'weights/last.pt'
                    if folder.exists():
                        raise RuntimeError('Interrupted unsealed training preserved: ' + str(folder))
                    rec = T.train(cfg, prof, seed)
                    with (folder / 'results.csv').open(encoding='utf8') as f:
                        rows = list(csv.DictReader(f))
                    assert len(rows) == 40 and int(float(rows[-1]['epoch'])) == 40
                    if dest != last:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copyfile(last, dest)
                    record = {'family': family, 'profile': prof, 'seed': seed, 'sha256': sha(dest),
                              'retrained': True, 'epochs': 40, 'training': rec,
                              'init_sha256': sha(capsule / cfg['train']['init_weights']),
                              'args_sha256': sha(folder / 'args.yaml'), 'results_sha256': sha(folder / 'results.csv'),
                              'train_stems': T.stems(cfg, prof)[0],
                              'train_input': cfg['train'].get('train_input', 'v3tr_orig')}
                write(mark, record)


def runtime_predict(repeat=False):
    from experiments import lib as L
    from experiments.followup import common as F
    from src.followup_analyzer import FollowupAnalyzer
    target = F.OUT / 'deployment/TEST_PREDICTIONS.json'
    if not repeat and target.exists():
        raise RuntimeError('Prediction export exists without completion receipt; preserved')
    ref = read(target)['images'] if repeat else None
    rows, differences = {}, []
    routes = {'3호기': 'dfl_src12', '1호기': 'dfl_src3_2', '2호기': 'dfl_src3_2'}
    stems = L.XC.test_stems(L.CFG)
    assert len(stems) == 79 and not set(stems).intersection(L.DEV)
    for prof in PROFILES:
        an = FollowupAnalyzer(prof, 17)
        if not an.compatible:
            raise RuntimeError('Runtime signature incompatible; FULL fallback cannot count as PASS')
        for s in stems:
            md = L.META[s]
            if routes[md['device']] != prof:
                continue
            out = an.analyze(image_path=L.XC.raw_path(L.CFG, s), metadata={
                    'calibration_id': md['device'], 'session': md['date'], 'preprocessed': False})
            assert an.compatible and out['rules_version'] == 'XGD-1.2.0'
            assert out['model_calls'] == 8 and out['object_count'] == len(out['detections'])
            rows[s] = {'device': md['device'], 'date': md['date'], **out}
            if repeat:
                a = sorted(d['center'] for d in out['detections'])
                b = sorted(d['center'] for d in ref[s]['detections'])
                delta = max((max(abs(x-y) for x,y in zip(c,d)) for c,d in zip(a,b)), default=0)
                if len(a) != len(b) or delta > .05 or out['decision'] != ref[s]['decision']:
                    differences.append({'stem': s, 'max_center_delta_px': delta,
                                        'count_equal': len(a) == len(b), 'decision_equal': out['decision'] == ref[s]['decision']})
        del an
    assert len(rows) == 79
    report = {'version': 'XGD-1.2.0', 'images': rows, 'evaluation79_GT_reads': 0,
              'inference_entrypoint': 'src.followup_analyzer.FollowupAnalyzer', 'mismatches': differences,
              'status': 'PASS' if not differences else 'FAIL', 'formal_qualification': 'UNQUALIFIED'}
    write(F.OUT / 'reproduction/REPEAT12.json' if repeat else target, report)
    if differences:
        raise RuntimeError('Reproduction decision/coordinate mismatch')
    if not repeat:
        export = F.OUT / 'deployment'
        with (export / 'test_predictions_images.csv').open('w', newline='', encoding='utf8') as f:
            w = csv.writer(f); w.writerow(['stem','device','decision','object_count','reason'])
            for s, r in rows.items():
                w.writerow([s,r['device'],r['decision'],r['object_count'],json.dumps(r['reason'],ensure_ascii=False)])
        with (export / 'test_predictions_boxes.csv').open('w', newline='', encoding='utf8') as f:
            w = csv.writer(f); w.writerow(['stem','x1','y1','x2','y2','confidence'])
            for s, r in rows.items():
                iw, ih = L.size_of(s); lines = []
                for d in r['detections']:
                    x1,y1,x2,y2 = d['bbox_xyxy']; score = d['confidence']
                    w.writerow([s,x1,y1,x2,y2,score])
                    lines.append(f'0 {(x1+x2)/2/iw:.10f} {(y1+y2)/2/ih:.10f} {(x2-x1)/iw:.10f} {(y2-y1)/ih:.10f} {score:.10f}')
                p = export / 'test_predictions_yolo' / (s + '.txt')
                p.parent.mkdir(exist_ok=True)
                p.write_text('\n'.join(lines) + ('\n' if lines else ''), encoding='utf8')


def worker(stage, mode):
    from experiments.followup import common as F
    if stage == 'prepare':
        from src.preprocess import build
        build()
    elif stage == 'train':
        worker_train(mode)
    elif stage == 'seal_predictions':
        from experiments.followup.preflight import main
        main()
    elif stage == 'collect':
        from experiments.followup.predict import run
        run('dfl', list(PROFILES), list(SEEDS), list(F.VIEWS), ['dev_clean'])
        run('v3only', list(PROFILES), list(SEEDS), ['base'], ['dev_clean'])
    elif stage == 'calibrate12':
        from experiments.followup import analyze as A, complete as C
        A.initialize()
        cfg = C.calibrate(read(Path.cwd() / 'REPRODUCTION_SELECTION.json'))
        assert cfg['version'] == 'XGD-1.2.0' and len(cfg['weights']) == 12
    elif stage == 'completed_contract12':
        from experiments.followup import analyze as A, complete as C
        from src.followup_analyzer import FollowupAnalyzer
        A.initialize()
        cfg = read(F.OUT / 'deployment/CONFIG.json')
        for prof in PROFILES:
            assert FollowupAnalyzer(prof).compatible
        C.completed_contract(cfg)
    elif stage == 'predict12':
        runtime_predict()
    elif stage == 'repeat12':
        runtime_predict(repeat=True)
    else:
        raise ValueError(stage)
    write(Path.cwd() / f'outputs/reproduction_stage_receipts/{stage}.json',
          {'stage': stage, 'status': 'PASS', 'version': 'XGD-1.2.0', 'evaluation79_GT_reads': 0})


def stage_artifacts(run, stage):
    capsule = run / 'runtime'
    paths = [capsule / f'outputs/reproduction_stage_receipts/{stage}.json']
    if stage == 'train':
        receipts = files_under(capsule / 'outputs/reproduction_receipts')
        paths += receipts
        for p in receipts:
            r = read(p); family, prof, seed = r['family'], r['profile'], r['seed']
            rel = f'weights/{prof}_s{seed}.pt' if family == 'dfl' else f'outputs/controls/v3only/retrain/{prof}_s{seed}/weights/last.pt'
            paths.append(capsule / rel)
    names = {'seal_predictions': ['RAW_COLLECTION_LOCK.json'],
             'calibrate12': ['deployment/CONFIG.json','deployment/CALIBRATION.json'],
             'completed_contract12': ['COMPLETED_PIPELINE_CONTRACT.json'],
             'predict12': ['deployment/TEST_PREDICTIONS.json'], 'repeat12': ['reproduction/REPEAT12.json']}
    paths.extend(capsule / 'outputs/followup' / n for n in names.get(stage, []))
    return {p.relative_to(run).as_posix(): sha(p) for p in paths}


def orchestrate(mode, resume=None):
    run, lock, status = validate_resume(resume) if resume else create_run(mode)
    if mode != lock['mode']:
        raise RuntimeError('Mode cannot change during resume')
    print('Reproduction directory:', run.relative_to(ROOT), flush=True)
    env = {k:v for k,v in os.environ.items() if k not in ('PYTHONPATH','PYTHONHOME')}
    env['XGD12_REFERENCE_ROOT'] = str(ROOT)
    try:
        for stage in STAGES:
            if stage in status['completed_stages']:
                continue
            status.update(status='RUNNING', current_stage=stage)
            write(run / 'STATUS.json', status)
            print('== XGD-1.2', stage, flush=True)
            with (run / (stage + '.log')).open('a', encoding='utf8') as log:
                result = subprocess.run([sys.executable, '-u', '-m', 'experiments.reproduce12', '--worker', stage,
                          '--mode', mode], cwd=run / 'runtime', env=env, stdout=log, stderr=subprocess.STDOUT)
            if result.returncode:
                raise RuntimeError(f'{stage} failed; preserved {stage}.log')
            status['completed_artifacts'].update(stage_artifacts(run, stage))
            status['completed_stages'].append(stage)
            status['new_model_training_executed'] = mode == 'full' and 'train' in status['completed_stages']
            write(run / 'STATUS.json', status)
        status.update(status='PASS', current_stage=None,
                      claim='complete fresh training reproduction' if mode == 'full' else 'reference-weight integration replay; no retraining')
        write(run / 'STATUS.json', status)
        write(run / 'FULL12_REPORT.json', {'status': status, 'lock_sha256': sha(run / 'REPRODUCTION_LOCK.json'),
                                         'original_inputs_unchanged': input_seal() == lock['inputs'],
                                         'output_manifest': status['completed_artifacts']})
        print('XGD-1.2 reproduction PASS:', status['claim'], flush=True)
    except BaseException as e:
        status.update(status='INTERRUPTED_OR_FAILED', error=str(e))
        write(run / 'STATUS.json', status)
        raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--mode', choices=('full','reference'), default='full')
    ap.add_argument('--resume')
    ap.add_argument('--worker', choices=STAGES)
    ap.add_argument('--plan', action='store_true')
    a = ap.parse_args()
    if a.worker:
        worker(a.worker, a.mode)
    elif a.plan:
        print(json.dumps({'version':'XGD-1.2.0','mode':a.mode,'stages':STAGES,
                          'fresh_models':12 if a.mode=='full' else 0,'policy':fixed_selection(),
                          'evaluation79_GT_reads':0},ensure_ascii=False,indent=2))
    else:
        orchestrate(a.mode, a.resume)


if __name__ == '__main__':
    main()
