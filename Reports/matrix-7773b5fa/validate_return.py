"""Check an exported virtual test form. No automatic acceptance of device results."""
from pathlib import Path
from collections import Counter
import json,sys,csv,hashlib
D=Path(__file__).resolve().parent
OPTIONS={'未测','符合预期','未触发','画面异常','重复触发','其他问题'}
GARDEN={'未测','符合预期','未触发','位置偏移','遮挡或出框','看不清'}
def require(ok,msg):
 if not ok:raise ValueError(msg)
def validate(data):
 require(isinstance(data,dict),'需要 JSON 对象')
 proof=json.loads((D/'evidence.json').read_bytes())
 require(data.get('apkSha256')==proof['apk'] and data.get('commit')==proof['source'],'包或源码版本不符')
 require(data.get('scope')=='PICO virtual target self-report','测试范围不符')
 require(all(isinstance(data.get(k),str) for k in ['device','comments','at']),'缺少设备、备注或时间字段')
 raw=(D/'matrix.csv').read_bytes()
 require(hashlib.sha256(raw).hexdigest()==proof['hashes']['matrix.csv'],'测试表校验失败')
 items={r[7][:-4]:(r[0],r[3]) for r in list(csv.reader(raw.decode('utf-8-sig').splitlines()))[1:29]}
 review=json.loads((D/'review.json').read_bytes())
 result={'status':'仅检查虚拟目标自报格式，未验收真机','deviceProvided':bool(data['device'].strip())}
 for group,key,expected,options in [
  ('observations','id',{x['id'] for x in review},OPTIONS),
  ('gardenChecks','check',{a+'-'+b for a in ('Statue','BronzeBeast') for b in ('preview','fit')},GARDEN)]:
  rows=data.get(group)
  require(isinstance(rows,list) and len(rows)==len(expected),group+' 数量不符')
  seen=set()
  counts=Counter()
  issues=[]
  for row in rows:
   require(isinstance(row,dict) and isinstance(row.get(key),str),group+' 缺少编号')
   idx=row[key]
   require(idx in expected and idx not in seen,group+' 编号未知或重复')
   if key=='id':
    require((row.get('case'),row.get('effect'))==items[idx],idx+' 场景或效果与编号不一致')
   seen.add(idx)
   value=row.get('result')
   require(isinstance(value,str) and value in options and isinstance(row.get('note'),str),idx+' 结果或备注无效')
   counts[value]+=1
   if value not in ('未测','符合预期'):issues.append(idx)
  result[group]=dict(recorded=len(rows)-counts['未测'],counts=dict(counts),issues=issues)
 return result
if __name__=='__main__':
 try:
  if len(sys.argv)!=2:raise ValueError('请指定一份导出的 JSON')
  print(json.dumps(validate(json.loads(Path(sys.argv[1]).read_bytes())),ensure_ascii=False,indent=2))
 except (ValueError,OSError) as err:sys.exit(str(err))
