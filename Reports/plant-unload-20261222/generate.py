from pathlib import Path
import subprocess,json,hashlib
d=Path(__file__).resolve().parent
proof=json.loads((d/'warm-checks.json').read_bytes())
for path,edits in json.loads((d/'edits.json').read_bytes()).items():
 lines=subprocess.check_output(['git','show',proof['parent']+':'+path]).decode().splitlines()
 for i,j,data in reversed(edits):lines[i:j]=data
 content=(chr(10).join(lines)+chr(10)).encode()
 assert hashlib.sha256(content).hexdigest()==proof['sources'][path],path
 (d/(Path(path).name+'.txt')).write_bytes(content)
