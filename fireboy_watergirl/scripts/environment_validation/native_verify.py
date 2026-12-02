"""Run only with the actual Gymnasium and Pygame packages installed."""
import json, os, subprocess, sys, platform
from pathlib import Path
from importlib.metadata import version

ROOT=Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import gymnasium, pygame
from gymnasium.utils.env_checker import check_env
from environment.env import FireWaterEnv
from scripts.environment_validation.episode_test import run


def main():
    versions={p:version(p) for p in ('gymnasium','pygame','numpy','pytest','PyYAML')}
    print('Native package versions:',versions,flush=True)
    log=ROOT/'results'/'environment_validation'/'native_test_log.txt'
    with log.open('w',encoding='utf-8') as f:
        f.write(str(versions)+'\n');f.flush()
        result=subprocess.run([sys.executable,'-m','pytest','-q','tests','game/rewards/test_reward.py'],stdout=f,stderr=subprocess.STDOUT)
    print(log.read_text(encoding='utf-8'),flush=True)
    result.check_returncode()
    checks=[]
    for level in range(1,11):
        env=FireWaterEnv(level)
        check_env(env,skip_render_check=True)
        env.close(); checks.append(level)
        print(f'Gymnasium check_env level {level:02}: PASS',flush=True)
    episodes=run(ROOT/'results'/'environment_validation'/'native_episode_results.json')
    report={'backend':'native Gymnasium + Pygame.Rect','python':platform.python_version(),'versions':versions,'pytest_exit_code':result.returncode,'checker_passed_levels':checks,'replay_passed':len(episodes['levels']),'random_smoke_passed':len(episodes['random_smoke'])}
    (ROOT/'results'/'environment_validation'/'native_summary.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
