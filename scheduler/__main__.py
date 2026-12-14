import argparse, json, time
from pathlib import Path
from .core import parse, solve

def main():
    a=argparse.ArgumentParser(); a.add_argument('input',type=Path); a.add_argument('--output',type=Path); args=a.parse_args()
    try:
        p=parse(json.loads(args.input.read_text())); start=time.perf_counter(); result=solve(p); result['elapsed_seconds']=round(time.perf_counter()-start,6)
    except (ValueError, KeyError, TypeError, OSError) as exc: a.exit(2,f'Error: {exc}\n')
    text=json.dumps(result,indent=2)+'\n'
    if args.output: args.output.parent.mkdir(parents=True,exist_ok=True); args.output.write_text(text)
    else: print(text,end='')
if __name__=='__main__': main()
