"""Orchestrate the repository's verified upstream PPO launcher; no new PPO loss."""
import argparse
import datetime
import subprocess
import sys
from pathlib import Path
from .checkpoint_manager import index, write_json
from .logger import export

ROOT = Path(__file__).resolve().parents[2]
LAYOUTS = ('cramped_room','asymmetric_advantages','coordination_ring','forced_coordination','counter_circuit_o_1order')

def parser():
    p = argparse.ArgumentParser()
    p.add_argument('--repo-root', required=True, type=Path)
    p.add_argument('--mode', choices=['smoke','train'], default='smoke')
    p.add_argument('--layout', choices=LAYOUTS, nargs='+', default=['cramped_room'])
    p.add_argument('--seed', type=int, nargs='+', default=[0])
    p.add_argument('--results-dir', type=Path, default=ROOT/'results')
    for name in ('iterations','workers','gpus','batch-size','minibatch-size','save-freq'):
        p.add_argument('--'+name, type=int)
    return p

def run(args):
    for layout in args.layout:
        for seed in args.seed:
            stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
            root = (args.results_dir/'self_play'/layout/f'seed_{seed}'/stamp).resolve()
            root.mkdir(parents=True, exist_ok=False)
            command = [sys.executable, str(ROOT/'scripts/self_play/ppo_selfplay.py'), '--repo-root', str(args.repo_root.resolve()), '--mode', args.mode, '--layout', layout, '--seed', str(seed), '--results-dir', str(root/'ray')]
            defaults = dict(iterations=2,workers=2,gpus=1,batch_size=800,minibatch_size=800,save_freq=1) if args.mode=='smoke' else dict(iterations=420,workers=30,gpus=1,batch_size=12000,minibatch_size=2000,save_freq=25)
            for name, default in defaults.items():
                value = getattr(args,name)
                value = default if value is None else value
                if value < (0 if name in ('workers','gpus') else 1): raise ValueError(name)
                command.extend(['--'+name.replace('_','-'),str(value)])
            write_json(root/'run_config.json', {'method':'self_play','layout':layout,'seed':seed,'command':command})
            write_json(root/'status.json', {'status':'running'})
            try:
                with (root/'training.log').open('w') as log:
                    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1, cwd=ROOT.parent)
                    for line in proc.stdout:
                        print(line,end='',flush=True); log.write(line); log.flush()
                    if proc.wait(): raise subprocess.CalledProcessError(proc.returncode,command)
                rows = export(root,'self_play',layout,seed)
                checkpoints = index(root)
                if max(r['iteration'] or 0 for r in rows) < int(command[command.index('--iterations')+1]): raise RuntimeError('Training stopped early')
                if max(c['iteration'] for c in checkpoints) < max(r['iteration'] or 0 for r in rows): raise RuntimeError('Final checkpoint missing')
                write_json(root/'status.json',{'status':'completed','rows':len(rows),'checkpoints':len(checkpoints)})
            except BaseException as exc:
                write_json(root/'status.json',{'status':'failed','error':repr(exc)})
                raise
