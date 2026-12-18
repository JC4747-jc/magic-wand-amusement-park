"""Transport lifecycle regressions; model predictions are explicit test doubles."""
import json
import socket
import struct
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import cv2
import numpy as np
import tcp_server as server


class ReconnectTests(unittest.TestCase):
  def test_multiple_candidates_preserve_low_score_and_pixel_coordinates_on_wire(self):
    config=server.InferenceConfig('cpu',False,640,.28,.7,5)
    boxes=[SimpleNamespace(cls=np.array([0]),conf=np.array([score]),
      xyxy=np.array([coords],dtype=float)) for score,coords in
      [(0.9,(3,4,13,24)), (0.3,(30,10,38,34)), (0.6,(45,12,53,30))]]
    result=SimpleNamespace(names={0:'lighter'},boxes=boxes,speed={})
    client,connection=socket.socketpair()
    client.settimeout(3)
    with patch.object(server,'run_yolo_predict',return_value=[result]):
      worker=threading.Thread(target=server.serve_client,args=(connection,None,'cpu',config,True),daemon=True)
      worker.start()
      try:
        self.send_frame(client,17)
        with client.makefile('rb') as response:
          payload=json.loads(response.readline())
        self.assertEqual((payload['frame_id'],payload['timestamp'],payload['width'],payload['height']),
          (17,1000,64,48))
        self.assertEqual(len(payload['detections']),3)
        self.assertEqual(payload['detections'][1],dict(
          **{'class':'Lighter'}, confidence=.3,centerX=34,centerY=22,x1=30,y1=10,x2=38,y2=34))
      finally:
        client.close()
        worker.join(3)
      self.assertFalse(worker.is_alive(),'Candidate response left session blocked')

  def test_busy_worker_returns_completed_then_latest_waiting_frame(self):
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
        buffer.publish(server.DecodedFrame(3,1200,64,48,image))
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
          received=[json.loads(response.readline())['frame_id'] for _ in range(2)]
        self.assertEqual(received,[1,3])
        self.assertEqual(buffer.dropped_frames,1)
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
