from frames import frames, dest, sha, save
from pathlib import Path
from zipfile import ZipFile, ZipInfo
import io,json
here = Path(__file__).parent
reviews = {
    424795616:"横向深色虫体，木纹反光。",
    415151235:"树皮左下角小目标。",
    402354490:"竖向银灰色虫体，木纹近景。",
    398995277:"斜向暗色虫体，低照度噪声。",
    396614941:"缝隙内单只，表面有反光。",
    396457227:"亮色背景单只，左上有高光。"
}
import sys
long="--long" in sys.argv
prefix="long-" if long else ""
if long:
    reviews={768534151:"粗糙浅色表面，一只深色细长虫体。",
             753166052:"瓷砖接缝处侧视，地面有反光。",
             738851333:"亮白背景，触须与足较淡。"}
rows=list(frames(long))
buf=io.BytesIO()
with ZipFile(buf,"w") as z:
    for row in rows:
        key=row["key"]
        note=reviews.pop(int(key.split("-")[-1]))
        label=row["side"]+"/labels/"+key+".txt"
        z.writestr(ZipInfo(label),b"")
        row.update(note=note,label=label,label_sha256=sha(b""),boxes=[])
assert not reviews
save(here/(prefix+"labels.zip"),buf.getvalue())
binding=dict(classes=["Cockroach","Spider"],training_approved=False,independent_review=False,
             labels_sha256=sha(buf.getvalue()),records=rows)
save(here/(prefix+"binding.json"),(json.dumps(binding,indent=2,ensure_ascii=False)+"\n").encode())
