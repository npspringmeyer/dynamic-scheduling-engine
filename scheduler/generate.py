"""Synthetic DAG fixtures; no external data or services."""
import argparse, json, random
from pathlib import Path

def generate(n=30, seed=42):
    if n < 1: raise ValueError('n must be positive')
    rng = random.Random(seed); horizon = max(60, n*7)
    tasks=[]
    for i in range(n):
        # Edges always point backward; include cross-project dependencies.
        candidates=list(range(max(0,i-8),i))
        preds=rng.sample(candidates,min(len(candidates),rng.randrange(3)))
        tasks.append({'id':f'T{i:05d}','project':f'P{i%5+1}', 'duration':rng.randint(1,3), 'predecessors':[f'T{j:05d}' for j in sorted(preds)], 'demands':{rng.choice(['engineering','analytics','design']):rng.randint(1,2)},'calendar':rng.choice(['weekdays','daily'])})
    return {'horizon':horizon,'capacities':{'engineering':4,'analytics':3,'design':2},'calendars':{'weekdays':[d for d in range(horizon) if d%7<5],'daily':list(range(horizon))},'tasks':tasks}

def main():
    a=argparse.ArgumentParser(); a.add_argument('--tasks',type=int,default=30); a.add_argument('--seed',type=int,default=42); a.add_argument('--output',type=Path,default=Path('data/demo.json')); args=a.parse_args()
    args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(json.dumps(generate(args.tasks,args.seed),indent=2)+'\n')
if __name__=='__main__': main()
