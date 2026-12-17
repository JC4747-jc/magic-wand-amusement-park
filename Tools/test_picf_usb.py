"""Static scene checks and real localhost sockets. ADB commands are mocked."""
import json,re,socket,tempfile,threading,unittest
from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
from capture_picf_dataset import ROOT, CaptureSession, Limits, fixture_jpeg, fixture_packet, serve, usb_route, SCENES, sha

class UsbChecks(unittest.TestCase):
    def setUp(self):
        self.mapped=None
        self.calls=[]
        def fake(command,**kwargs):
            self.assertEqual(command[1:3],['-s','mock-device'])
            args=command[3:]
            self.calls.append(args)
            if args==['get-state']:return SimpleNamespace(stdout='device')
            if args==['reverse','--list']:
                return SimpleNamespace(stdout='UsbFfs tcp:5005 '+self.mapped if self.mapped else '')
            if args[:3]==['reverse','--no-rebind','tcp:5005']:
                self.assertIsNone(self.mapped)
                self.mapped=args[3]
            else:
                self.assertEqual(args,['reverse','--remove','tcp:5005'])
                self.mapped=None
            return SimpleNamespace(stdout='')
        stub=patch('capture_picf_dataset.subprocess.run',side_effect=fake)
        stub.start()
        self.addCleanup(stub.stop)

    def test_route_ownership(self):
        events=[]
        route=lambda:usb_route('mock-device',15055,lambda name,**kw:events.append(name))
        self.mapped='tcp:5005'
        with self.assertRaises(RuntimeError),route():self.fail()
        self.assertEqual(self.mapped,'tcp:5005')
        self.mapped=None
        with self.assertRaises(TimeoutError),route():raise TimeoutError()
        self.assertIsNone(self.mapped)
        with route():self.mapped='tcp:12345'
        self.assertEqual(self.mapped,'tcp:12345')
        self.assertEqual(events[-1],'usb_route_missing_or_changed')

    def test_bridge_and_six(self):
        paths={}
        def source(p):
            raw=(ROOT/p).read_bytes()
            paths[p]=sha(raw)
            return raw.decode('utf-8-sig').replace('\r','')
        build=source('ProjectSettings/EditorBuildSettings.asset')
        scripts='Assets/Scripts/Perception/'
        self.assertIn('sender.SceneProfile=discoveryMode?(byte)7:(byte)((int)controller.scenario+1);',source(scripts+'ParkStereoReceiver.cs'))
        self.assertIn('if (sceneId > 0) packet[o++] = sceneId;',source(scripts+'PicoYoloFrameSender.cs'))
        ui=source(scripts+'ParkSharedInterface.cs')
        self.assertIn('else SceneManager.LoadScene("Park"+command)',ui)
        self.assertIn('if(profile=="room" && !roomAcknowledged)',ui)
        scenes=['BridgeStereoFusion','ParkTree','ParkBugs','ParkStatue','ParkRoom','ParkPlant','ParkPet']
        self.assertEqual(re.findall(r'enabled: 1\n    path: Assets/Scenes/(\w+)\.unity',build),scenes)
        for n,scene in enumerate(scenes):
            text=source('Assets/Scenes/'+scene+'.unity')
            blocks=dict(re.findall(r'--- !u!114 &(\d+)\n(.*?)(?=\n--- |\Z)',text,re.S))
            def component(name):
                guid=re.search('guid: (\\w+)',source(scripts+name+'.cs.meta'))[1]
                [(key,body)]=[(k,v) for k,v in blocks.items() if 'guid: '+guid+',' in v]
                self.assertIn('m_Enabled: 1',body)
                return key,body
            def ref(body,field):
                return re.search(r'\n  '+field+r': \{fileID: (\d+)\}',body)[1]
            tcp,client=component('TcpClient')
            self.assertIn('m_Host: 127.0.0.1\n  m_Port: 5005\n  m_AutoConnect: 1\n  m_AutoReconnect: 1',client)
            _,menu=component('ParkSharedInterface')
            self.assertEqual(ref(menu,'transport'),tcp)
            self.assertIn('replayMode: 0',menu)
            if not n:
                self.assertEqual(ref(menu,'controller'),'0')
                continue
            sender,sending=component('PicoYoloFrameSender')
            self.assertEqual(ref(sending,'m_TcpClient'),tcp)
            self.assertIn('m_Enabled: 0',blocks[ref(sending,'m_Capture')])
            receiver,recv=component('ParkStereoReceiver')
            self.assertEqual(ref(menu,'receiver'),receiver)
            self.assertEqual(ref(recv,'sender'),sender)
            self.assertEqual(ref(recv,'transport'),tcp)
            self.assertIn('discoveryMode: 0',recv)
            _,stereo=component('Stereo/PicoStereoCapture')
            self.assertEqual(ref(stereo,'parkReceiver'),receiver)
            ctrl=blocks[ref(recv,'controller')]
            self.assertEqual(ref(menu,'controller'),ref(recv,'controller'))
            self.assertIn('simulation: 0',ctrl)
            self.assertIn('scenario: '+str(n-1)+'\n',ctrl)
            self.assertEqual(scene[4:].lower(),SCENES[n])
            self.loop(n)
        print(json.dumps(dict(scope='serialized wiring + synthetic TCP, mocked ADB',inputs=paths),indent=2))

    def loop(self,n):
        with tempfile.TemporaryDirectory() as tmp:
            s=CaptureSession(Path(tmp)/'test', 'mock-device',SCENES[n],'pico_camera_claimed',
                             Limits(images=1,seconds=5,connections=4,idle_seconds=2))
            replies=[]
            jpeg=fixture_jpeg('blue')
            def send(addr):
                for version,scene in [(1,0),(2,7),(2,n)]:
                    try:
                        with socket.create_connection(addr,timeout=1) as conn:
                            conn.sendall(fixture_packet(jpeg,version=version,scene=scene))
                            with conn.makefile('rb') as stream:
                                line=stream.readline(4096)
                                if line:replies.append(json.loads(line))
                    except ConnectionResetError:pass
            workers=[]
            def ready(addr):
                self.assertEqual(self.mapped,'tcp:'+str(addr[1]))
                workers.append(threading.Thread(target=send,args=(addr,)))
                workers[0].start()
            serve(s,port=0,ready=ready,usb_serial='mock-device')
            workers[0].join(2)
            self.assertFalse(workers[0].is_alive())
            self.assertIsNone(self.mapped)
            self.assertEqual(s.stop_reason,'image_cap')
            self.assertEqual(len(replies),1)
            self.assertEqual(replies[0]['status'],'CAPTURE_ONLY')
            self.assertEqual(replies[0]['scene'],SCENES[n])
            self.assertEqual(replies[0]['detections'],[])
            self.assertEqual([r['wire_scene'] for r in s.records],[SCENES[n]])
            self.assertEqual((s.output/'images/0001.jpg').read_bytes(),jpeg)

if __name__=='__main__':unittest.main()
