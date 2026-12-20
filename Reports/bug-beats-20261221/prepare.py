from pathlib import Path as P
import subprocess
d=P(__file__).resolve().parent
parent='e5a8d04a30152c0bbfc0a90c0e86775cbcc40491'
def prior(name):
 return subprocess.check_output(['git','show',parent+':Reports/bug-replay-20261221/'+name]).decode('utf8').replace('\r\n','\n')
for name in ['run.ps1','dance.ps1']:
 s=prior(name).replace("foreach($actor in ","foreach($actor in 'Assets/Scripts/MagicMR/ParkFeedbackMeshes.cs',").replace('bug-replay-20261221-',d.name+'-')
 (d/name).write_text(s,encoding='utf8')
s=prior('Replay.cs.txt')
s=s.replace('Capture("dance");','''Require(Feedback("BeatNote")==6&&Feedback("Star")==0,"B note allocation");
                var note=pool.First(m=>m.sharedMesh.name=="ParkFeedback_BeatNote").sharedMesh;
                Require(note.vertexCount==56&&note.triangles.Length==324,"Open note mesh");
                Require(pool.Count(m=>m.sharedMesh.name=="ParkFeedback_BeatNote"&&m.transform.localScale.x>.04f)>=2,"Beat overlap");
                Capture("dance");''')
s=s.replace('if(actor.Busy)return;StartC(5);','''if(actor.Busy)return;Capture("release");Later(23,.72);}
            else if(phase==23){Supply();Require(Feedback()==0,"B did not expire");StartC(5);''')
s=s.replace('Feedback("Star")>0','Feedback("Star")==24&&Feedback("BeatNote")==0')
s=s.replace('Require(pool.Count(m=>m.sharedMesh.name=="ParkFeedback_BeatNote"&&m.transform.localScale.x>.04f)>=2,"Beat overlap");','if(pool.Count(m=>m.sharedMesh.name=="ParkFeedback_BeatNote"&&m.transform.localScale.x>.04f)<3)return;')
s=s.replace("phase<=22","phase<=23").replace('Require(Feedback()==0,"B did not expire")','Require(actor.tracked&&controller.selected==actor&&Feedback()==0,"B expiry or track lost")')
(d/'Replay.cs.txt').write_text(s,encoding='utf8')
