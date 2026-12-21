"""Exercise the standalone Pet-head service in an isolated source directory."""
import argparse
import ast
import hashlib
import json
import math
import os
from pathlib import Path
import socket
import struct
import subprocess
import sys
import time

import cv2
import numpy as np


ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT/'Reports/bridge-live-pet-runtime-head-20261123-v9'
FRAMES = Path('D:/MagicMRSourceCandidate/pet-totalrecon-source-20261123/rectified-head-continuity-f425')
FILES = ('pet_head_bridge.py','pet_head_geometry.py','pose_bridge.py','pose_availability.py',
         'detector_config.py','test_pet_head_bridge.py')


def write_stage(stage):
    stage.mkdir()
    frozen='ea73167117cae4d5cf68261b007c92f17763aa89'
    for name in FILES:
        src=ROOT/'object-detection-demo'/name
        data=src.read_bytes() if name.startswith(('pet_head','test_pet_head')) else subprocess.check_output(
            ['git','show',f'{frozen}:object-detection-demo/{name}'],cwd=ROOT,timeout=10)
        (stage/name).write_bytes(data)


def send_block(socket_, payload):
    socket_.sendall(struct.pack('<I',len(payload))+payload)


def make_request():
    baseline = [ast.literal_eval(line) for line in (REFERENCE/'head-service.log').read_text().splitlines() if line.startswith('{')]
    packets = [json.loads(line) for line in (REFERENCE/'captures/live-picf-replies.jsonl').read_text().splitlines()]
    editor = json.loads((REFERENCE/'editor-input.json').read_bytes())
    metadata = {entry['source']:entry for entry in editor['frames']}
    for source, previous in zip((30,31,32),baseline[:3],strict=True):
        packet=packets[previous['frame_id']-1]
        hit=next(d for d in packet['detections'] if d['instance_id']==previous['instance_id'])
        header={key:previous[key] for key in ('schema','session','frame_id','timestamp','instance_id')}
        optics=json.loads((FRAMES/'optics.json').read_bytes())[str(source)]
        box=[hit[key] for key in ('x1','y1','x2','y2')]
        header.update(zip(('x1','y1','x2','y2'),box,strict=True))
        header.update(width=640,height=480,disparity=previous['disparityUsed'],focal=optics['fx'],baseline=optics['baseline'])
        centre_x,centre_y=(box[0]+box[2])/2,(box[1]+box[3])/2
        radius=max(box[2]-box[0],box[3]-box[1])*.625+8
        top=max(0,math.floor(centre_y-radius))
        bottom=min(480,math.ceil(centre_y+radius))
        folder=FRAMES/f'{source:05d}'
        assert hashlib.sha256((folder/'left.png').read_bytes()).hexdigest()==metadata[source]['originalImageSha256']['left.png']
        right=(folder/'right.gray').read_bytes()
        assert hashlib.sha256(right).hexdigest()==metadata[source]['files']['right.gray']
        images=(cv2.cvtColor(cv2.imread(str(folder/'left.png')),cv2.COLOR_BGR2RGBA),
                np.frombuffer(right,dtype=np.uint8).reshape(480,640))
        payloads=[]
        for eye,image,offset in zip(('left','right'),images,(0,header['disparity']),strict=True):
            origin=max(0,math.floor(centre_x-offset-radius))
            end=min(640,math.ceil(centre_x-offset+radius))
            header[f'{eye}_x']=origin
            header[f'{eye}_w']=end-origin
            payloads.append(image[top:bottom,origin:end].tobytes())
        header.update(top=top,crop_h=bottom-top)
        yield previous, header, payloads


def verify_cli(stage, model, out):
    sys.path.insert(0,str(stage))
    from pose_bridge import receive_json, send_json

    env={name:value for name,value in os.environ.items() if name not in ('PYTHONPATH','PYTHONHOME')}
    env.update(PYTHONDONTWRITEBYTECODE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    tests=subprocess.run([sys.executable,'-m','unittest','-q','test_pet_head_bridge'],cwd=stage,env=env,
                         capture_output=True,check=True,timeout=15)
    (out/'protocol-tests.txt').write_bytes(tests.stdout+tests.stderr)
    with socket.socket() as temporary:
        temporary.bind(('127.0.0.1',0))
        port=temporary.getsockname()[1]
    env.update(OPENCV_FOR_THREADS_NUM='1',MKL_NUM_THREADS='1')
    entry=[sys.executable,str(stage/'pet_head_bridge.py'),'--model',str(model),'--port',str(port)]
    with (out/'cli.log').open('wb') as log:
        process=subprocess.Popen(entry,cwd=stage,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
        try:
            deadline=time.monotonic()+15
            while b'PET HEAD READY' not in (out/'cli.log').read_bytes():
                if process.poll() is not None or time.monotonic()>deadline:
                    raise RuntimeError('Packaged service did not start')
                time.sleep(.05)
            with socket.create_connection(('127.0.0.1',port),timeout=5) as bad:
                send_json(bad,[])
                assert bad.recv(1)==b''
            observed=[]
            with socket.create_connection(('127.0.0.1',port),timeout=5) as good:
                for previous, request, payloads in make_request():
                    start=time.monotonic()
                    send_json(good,request)
                    for payload in payloads:
                        send_block(good,payload)
                    reply=receive_json(good)
                    assert all(reply[key]==previous[key] for key in ('schema','session','frame_id','timestamp','instance_id','verified'))
                    delta=max(abs(reply[key]-previous[key]) for key in ('x','y','disparity'))
                    assert delta<.01,(reply,previous)
                    observed.append(dict(frame=previous['frame_id'],maxDelta=delta,
                                         replyAgeMs=(time.monotonic()-start)*1000))
            assert len(observed)==3
            record=dict(modelSha256=hashlib.sha256(model.read_bytes()).hexdigest(),publishedFiles={name:hashlib.sha256((stage/name).read_bytes()).hexdigest() for name in FILES},
                        malformedClientClosed=True,matchedReplies=observed)
            (out/'result.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
        finally:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=5)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',type=Path,required=True)
    parser.add_argument('--model',type=Path,required=True)
    parser.add_argument('--verify-out',type=Path)
    options=parser.parse_args()
    options.verify_out.mkdir()
    write_stage(options.stage)
    verify_cli(options.stage,options.model,options.verify_out)
