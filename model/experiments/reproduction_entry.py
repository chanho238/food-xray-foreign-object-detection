"""Actual XGD-1.2 entrypoint. Default replays the signed submission.
full trains twelve models + NEW 1.2 calibration + actual 1.2 predictions.
integration12 tests the same path with submitted weights, explicitly no training.
"""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def call(*args):
    subprocess.run([sys.executable, '-u', *args], cwd=ROOT, check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('command', nargs='?', default='replay12',
                    choices=('replay12','prepare','predict12','full','integration12','check'))
    ap.add_argument('--resume', help='sealed directory under outputs/reproduction12/')
    ap.add_argument('--plan', action='store_true', help='print stages without execution')
    a = ap.parse_args()
    if (a.resume or a.plan) and a.command not in ('full','integration12'):
        ap.error('--resume/--plan only apply to full/integration12')
    if a.command in ('full','integration12'):
        args = ['-m','experiments.reproduce12','--mode','full' if a.command=='full' else 'reference']
        if a.resume: args += ['--resume',a.resume]
        if a.plan: args += ['--plan']
        call(*args)
        return
    if a.command in ('prepare','replay12','check'):
        call('-m','src.preprocess')
    if a.command == 'check':
        call('-m','src.train_dfl','--check')
    if a.command in ('predict12','replay12'):
        from src.followup_analyzer import FollowupAnalyzer
        for profile in ('dfl_src12','dfl_src3_2'):
            if not FollowupAnalyzer(profile).compatible:
                raise RuntimeError('Submitted 1.2 signature incompatible; reproduction blocked')
        call('-m','experiments.followup.rerun12')


if __name__ == '__main__':
    main()
