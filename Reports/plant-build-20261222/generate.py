from pathlib import Path
import hashlib,subprocess,json
d=Path(__file__).resolve().parent
rev='887ccbe50f1f9da121c241110c0087f1e2414fc6'
get='System.Diagnostics.Stopwatch.GetTimestamp()'
rec='Perception/ParkStereoReceiver.cs'
ctrl='MagicMR/ParkController.cs'
nat='MagicMR/ParkActor.NaturalPlants.cs'
edits={
 rec:[
 ('float resultAge=Time.realtimeSinceStartup-capturedAt;', 'float resultAge=Time.realtimeSinceStartup-capturedAt; long beginProbe=CLOCK,depthProbe=0,observeProbe=0; ParkController.buildPhases=""; ParkController.createProbe=ParkController.buildProbe=ParkController.loadProbe=ParkController.cloneProbe=0;'),
 ('var estimate=StereoPatchMatcher.EstimateDepth(', 'long tDepth=CLOCK; var estimate=StereoPatchMatcher.EstimateDepth('),
 ('if(controller.scenario==ParkScenario.Bugs && estimate.valid', 'depthProbe+=CLOCK-tDepth; if(controller.scenario==ParkScenario.Bugs && estimate.valid'),
 ('controller.Observe(d.instance_id,cls,world); located=true;', 'long tObserve=CLOCK; controller.Observe(d.instance_id,cls,world); observeProbe+=CLOCK-tObserve; located=true;'),
 ('if(located) { Status="TRANSLATION_ONLY:', 'long endProbe=CLOCK; if(located) { Status="TRANSLATION_ONLY:'),
 ('if(treeFrame)controller.EndTreeFrame(frameTreeIds);','if(treeFrame)controller.EndTreeFrame(frameTreeIds);')
 ],
 ctrl:[
 ('public void Observe(string id,string cls,Vector3 point)','public static string buildPhases; public static long createProbe,buildProbe,loadProbe,cloneProbe; public void Observe(string id,string cls,Vector3 point)'),
 ('actor=Create(id,cls,point,false);','long tCreate=CLOCK; actor=Create(id,cls,point,false); createProbe+=CLOCK-tCreate;'),
 ('actor.gameObject.SetActive(true); actor.Build();','actor.gameObject.SetActive(true); long tBuild=CLOCK; actor.Build(); buildProbe+=CLOCK-tBuild;')],
 nat:[
 ('var prefab=Resources.Load<GameObject>("MagicMR/NaturalModels/Haworthia");','long tLoad=CLOCK; var prefab=Resources.Load<GameObject>("MagicMR/NaturalModels/Haworthia"); ParkController.loadProbe+=CLOCK-tLoad;'),
 ('var model=Instantiate(prefab,visual,false);','long tClone=CLOCK; var model=Instantiate(prefab,visual,false); ParkController.cloneProbe+=CLOCK-tClone;')]
}
edits['MagicMR/ParkActor.cs']=[
 ('BuildNaturalPlant();','long phase=CLOCK; BuildNaturalPlant(); long leaves=CLOCK;'),
 ('BuildNaturalBlossom();','BuildNaturalBlossom(); blossomDone=CLOCK; plantStart=phase; leavesDone=leaves;'),

 ('if (built) return; built = true;', 'if (built) return; built = true; long plantStart=0,leavesDone=0,blossomDone=0;'),
 ('preview=Part(transform,"Gesture preview"', 'long effectsDone=CLOCK; preview=Part(transform,"Gesture preview"'),
 ('ResetEffects(); currentColor=targetColor;', 'long poolDone=CLOCK; ResetEffects(); long resetDone=CLOCK; currentColor=targetColor;'),
 ('if(scenario==ParkScenario.Plant)BuildPlantDialogue(neutralBounds);','long selectionDone=CLOCK; if(scenario==ParkScenario.Plant)BuildPlantDialogue(neutralBounds); ParkController.buildPhases += $" {leavesDone-plantStart} {blossomDone-leavesDone} {effectsDone-blossomDone} {poolDone-effectsDone} {resetDone-poolDone} {selectionDone-resetDone} {CLOCK-selectionDone}";')]
def generate():
 manifest={}
 for key,changes in edits.items():
  path='Assets/Scripts/'+key
  src=subprocess.check_output(['git','show',rev+':'+path]).decode()
  for marker,repl in changes:
   assert src.count(marker)==1,(path,marker,src.count(marker))
   src=src.replace(marker,repl.replace('CLOCK',get))
  if key==rec:
   line=next(x for x in src.splitlines() if 'long endProbe=' in x)
   src=src.replace(line,line+'\n            if(located) Debug.Log($"[PlantProbe] {f.frame_id} {System.Diagnostics.Stopwatch.Frequency} {endProbe-beginProbe} {depthProbe} {observeProbe} {ParkController.createProbe} {ParkController.buildProbe} {ParkController.loadProbe} {ParkController.cloneProbe}{ParkController.buildPhases}");')
  data=src.encode()
  manifest[path]=hashlib.sha256(data).hexdigest()
  (d/(Path(key).name+'.txt')).write_bytes(data)
 (d/'probes.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':generate()
