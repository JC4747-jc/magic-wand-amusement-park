"""Transport lifecycle regressions; model predictions are explicit test doubles."""
import json
import socket
import struct
import threading
import tempfile
from pathlib import Path
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import cv2
import numpy as np
import tcp_server as server


class ReconnectTests(unittest.TestCase):
  def test_prewarm_options(self):
    with patch('sys.argv', ['tcp_server.py']):
      self.assertIsNone(server.parse_args().prewarm_scene)
    for name in ('room', 'plant', 'pet', 'tree', 'bugs', 'statue'):
      with patch('sys.argv', ['tcp_server.py', '--prewarm-scene', name, '--profiles', 'trial.json']):
        options = server.parse_args()
        self.assertEqual(options.prewarm_scene, name)
        self.assertEqual(str(options.profiles), 'trial.json')


  def test_newest_frame_is_processed_without_waiting_for_a_third(self):
    config=server.InferenceConfig('cpu',False,640,.4,.7,1)
    result=SimpleNamespace(names={0:'lighter'},boxes=[],speed={})
    image=np.zeros((48,64,3),np.uint8)
    buffer=server.LatestFrameBuffer()
    buffer.publish(server.DecodedFrame(1,1000,64,48,image))
    calls=[]
    def predict(*args):
      calls.append(1)
      if len(calls)==1:
        buffer.publish(server.DecodedFrame(2,1100,64,48,image))
      return [result]
    client,connection=socket.socketpair()
    client.settimeout(3)
    stop=threading.Event()
    with patch.object(server,'run_yolo_predict',side_effect=predict):
      worker=threading.Thread(target=server.inference_loop,args=(connection,None,buffer,
        server.PerfAggregator(),stop,True,threading.Lock(),'cpu',config),daemon=True)
      worker.start()
      try:
        with client.makefile('rb') as response:
          payload=json.loads(response.readline())
        self.assertEqual(payload['frame_id'],2)
        self.assertEqual(len(calls),2)
      finally:
        stop.set()
        with buffer._cond: buffer._cond.notify_all()
        client.close()
        worker.join(3)
        connection.close()
      self.assertFalse(worker.is_alive())

  def send_frame(self, client, frame_id):
    ok, jpeg = cv2.imencode('.jpg', np.zeros((48,64,3), np.uint8))
    self.assertTrue(ok)
    client.sendall(b'PICF'+bytes([1])+struct.pack('<IqIII',frame_id,1000,64,48,len(jpeg))+jpeg.tobytes())

  def test_consecutive_sessions_have_fresh_buffers(self):
    config=server.InferenceConfig('cpu',False,640,.4,.7,1)
    result=SimpleNamespace(names={0:'lighter'},boxes=[],speed={})
    with patch.object(server,'run_yolo_predict',return_value=[result]):
      for frame_id in (9,1):
        client,connection=socket.socketpair()
        client.settimeout(3)
        worker=threading.Thread(target=server.serve_client,args=(connection,None,'cpu',config,True),daemon=True)
        worker.start()
        try:
          self.send_frame(client,frame_id)
          with client.makefile('rb') as response:
            payload=json.loads(response.readline())
          self.assertEqual(payload['frame_id'],frame_id)
          self.assertEqual(payload['detections'],[])
        finally:
          client.close()
          worker.join(3)
        self.assertFalse(worker.is_alive(),'Disconnected session left worker blocked')

  def test_warmed_room_predictor_survives_reconnect_without_reusing_ids(self):
    config=server.InferenceConfig('cpu',False,640,.4,.7,1)
    tmp=tempfile.TemporaryDirectory()
    self.addCleanup(tmp.cleanup)
    profiles=Path(tmp.name)/'profiles.json'
    profiles.write_text(json.dumps({'room':dict(weights='room.pt', allowed=['chair'],
        aliases={}, validation='PUBLIC_BASELINE_ONLY_PICO_PENDING')}))
    (profiles.parent/'room.pt').write_bytes(b'fixture')
    loaded=[]
    def load(path):
      loaded.append(path)
      return SimpleNamespace(names={0:'chair'})
    def predict(*args):
      return [SimpleNamespace(speed={})]
    def decode(result):
      return [dict(class_id=0, **{'class':'chair'}, confidence=.9,x1=0,y1=0,x2=12,y2=12)]
    router=server.SceneRouter(None,server.WEIGHTS_PATH,profiles,predict,decode,config,'cpu',loader=load)
    digest=router.prewarm('room',None)
    _,jpeg=cv2.imencode('.jpg',np.zeros((48,64,3),np.uint8))
    ids=[]
    for _ in range(2):
      client,connection=socket.socketpair()
      client.settimeout(3)
      worker=threading.Thread(target=server.serve_client,args=(connection,None,'cpu',config,True,router),daemon=True)
      worker.start()
      try:
        client.sendall(b'PICF'+bytes([2,4])+struct.pack('<IqIII',1,1000,64,48,len(jpeg))+jpeg.tobytes())
        with client.makefile('rb') as response:
          payload=json.loads(response.readline())
        self.assertEqual(payload['weights_sha256'],digest)
        ids.append(payload['detections'][0]['instance_id'])
      finally:
        client.close()
        worker.join(3)
      self.assertFalse(worker.is_alive())
      self.assertFalse(router.trackers)
    self.assertNotEqual(ids[0],ids[1])
    self.assertEqual(len(loaded),1)

  def test_worker_failure_unblocks_receiver(self):
    config=server.InferenceConfig('cpu',False,640,.4,.7,1)
    client,connection=socket.socketpair()
    client.settimeout(3)
    with patch.object(server,'run_yolo_predict',side_effect=ConnectionError('test worker failure')):
      worker=threading.Thread(target=server.serve_client,args=(connection,None,'cpu',config,True),daemon=True)
      worker.start()
      try:
        self.send_frame(client,1)
        self.assertEqual(client.recv(1),b'')
      finally:
        client.close()
        worker.join(3)
      self.assertFalse(worker.is_alive(),'Receiver blocked after inference worker stopped')


if __name__=='__main__':
  unittest.main(verbosity=2)
