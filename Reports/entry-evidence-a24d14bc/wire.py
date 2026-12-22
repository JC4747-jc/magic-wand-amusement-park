"""Local, opt-in packet witness for the existing PICF service."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

LIMIT = 128 * 1024**2
MAX_FRAME = 2 * 1024**2


class Witness:
    def __init__(self, directory):
        self.root = Path(directory)
        self.root.mkdir(mode=0o700, exist_ok=False)
        self.keys = set()
        self.size = 0
        self.start = None
        self.closed = False

    def observe(self, packet):
        frame, stamp, w, h, jpeg, scene = packet
        if self.closed or scene != 'discovery':
            return
        now = time.monotonic()
        if self.start is None:
            self.start = now
        key = (frame, stamp)
        if (now - self.start >= 120 or len(self.keys) >= 1200 or
                self.size + len(jpeg) > LIMIT or not 0 < len(jpeg) <= MAX_FRAME or
                (w, h) != (640, 480) or min(key) <= 0 or key in self.keys or
                shutil.disk_usage(self.root).free < 2 * 1024**3):
            self.closed = True
            print('Discovery JPEG recording stopped at limit or invalid frame.', flush=True)
            return
        name = f'{frame}-{stamp}.jpg'
        with (self.root / name).open('xb') as stream:
            stream.write(jpeg)
        row = dict(frame_id=frame, timestamp=stamp, scene=scene, width=w, height=h,
                   sha256=hashlib.sha256(jpeg).hexdigest())
        with (self.root / 'wire.jsonl').open('a', encoding='ascii') as stream:
            stream.write(json.dumps(row) + '\n')
        self.keys.add(key)
        self.size += len(jpeg)


def attach(service, witness):
    original = service.read_pico_frame

    def receive(conn, *, include_scene=False):
        packet = original(conn, include_scene=True)
        try:
            witness.observe(packet)
        except OSError as error:
            witness.closed = True
            print('Discovery JPEG recording stopped:', error, flush=True)
        return packet if include_scene else packet[:5]

    service.read_pico_frame = receive
    serve = service.serve_client

    class ObservedSocket:
        def __init__(self, conn):
            self.conn = conn

        def __getattr__(self, key):
            return getattr(self.conn, key)

        def sendall(self, data):
            self.conn.sendall(data)
            if witness.closed or len(data)>65536:
                return
            try:
                obj=json.loads(data)
                if obj.get('scene')!='discovery':
                    return
                frame, stamp=obj['frame_id'],obj['timestamp']
                if type(frame)==type(stamp)==int and (frame,stamp) in witness.keys:
                    if witness.size+len(data)>LIMIT or shutil.disk_usage(witness.root).free<2*1024**3:
                        witness.closed=True
                        return
                    with (witness.root/f'{frame}-{stamp}.json').open('xb') as f:
                        f.write(data)
                    witness.size+=len(data)
            except (OSError,ValueError,TypeError,KeyError,AttributeError) as exc:
                witness.closed=True
                print('Reply recording stopped:',exc,flush=True)

    def serve_observed(conn,*args,**kwargs):
        return serve(ObservedSocket(conn),*args,**kwargs)

    service.serve_client=serve_observed


if __name__ == '__main__':
    if len(sys.argv) < 3 or sys.argv[1] != '--record-discovery':
        raise SystemExit('Use --record-discovery NEW_PRIVATE_FOLDER followed by tcp_server.py options.')
    folder = sys.argv[2]
    del sys.argv[1:3]
    here=Path(__file__).resolve().parent
    sys.path.insert(0,str(here if (here/'tcp_server.py').is_file() else here.parents[1]/'object-detection-demo'))
    import tcp_server
    attach(tcp_server, Witness(folder))
    tcp_server.main()
