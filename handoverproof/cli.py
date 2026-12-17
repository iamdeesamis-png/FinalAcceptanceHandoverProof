import argparse,json
from pathlib import Path
from .core import build_handover
def main():
 p=argparse.ArgumentParser(); p.add_argument("--root",default=".."); p.add_argument("--out")
 a=p.parse_args(); result=build_handover(a.root); data=json.dumps(result,indent=2,sort_keys=True)+"\n"
 if a.out: Path(a.out).write_text(data)
 print(data,end="")
if __name__=="__main__": main()
