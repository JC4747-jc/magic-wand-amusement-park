"""Verify raw Unity payload bytes directly against Git objects, independently of worktree changes."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('revision', help='Commit or tree containing the tested Editor regression change')
    args = parser.parse_args()
    frozen = json.loads(Path(__file__).with_name('candidate-input.json').read_bytes())
    revision = subprocess.check_output(['git', 'rev-parse', '--verify', args.revision+'^{tree}']).decode().strip()
    rows = subprocess.check_output(['git','ls-tree','-r','-z',revision,'--','Assets','Packages','ProjectSettings']).decode().strip('\0').split('\0')
    objects = {path: header.split()[2] for header,path in (row.split('\t',1) for row in rows)}
    expected = {row['path']:row['sha256'] for row in frozen['payloadFiles']}
    if len(expected)!=1860 or len(expected)!=len(frozen['payloadFiles']):
        raise ValueError('Unexpected or duplicate inputs')
    with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        for path, digest in expected.items():
            proc.stdin.write(objects[path].encode()+b'\n')
            proc.stdin.flush()
            oid,kind,size = proc.stdout.readline().split()
            if kind!=b'blob' or oid.decode()!=objects[path]:
                raise ValueError(path)
            data = proc.stdout.read(int(size))
            if path=='Assets/Scripts/MagicMR/ParkController.cs' and args.revision==frozen['gitHead']:
                if hashlib.sha256(data).hexdigest()!='25b361b5793e5f244d58060b543c733c05cdbca7aace48bca6a16b7b1e246a2c':
                    raise ValueError('Unexpected base controller')
                data=Path(__file__).with_name('ParkController.cs.txt').read_bytes()
                if digest!=frozen['candidateOverride']:
                    raise ValueError('Unexpected override')
            if proc.stdout.read(1)!=b'\n' or hashlib.sha256(data).hexdigest()!=digest:
                raise ValueError(path)
        proc.stdin.close()
        if proc.wait()!=0:
            raise RuntimeError('git cat-file failed')
    print(revision, frozen['candidateOverride'], len(expected), 'verified. Outside build manifest:',sorted(objects.keys()-expected.keys()))

if __name__ == '__main__':
    main()


