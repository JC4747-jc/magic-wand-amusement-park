import sys,cv2,hashlib
from pathlib import Path
import tcp_server
dest=Path(sys.argv.pop(1))
dest.mkdir()
decode=cv2.imdecode
count=0
def capture(arr,flags):
    global count
    image=decode(arr,flags)
    count+=1
    if count<=4:
        (dest/f'{count}.jpg').write_bytes(arr.tobytes())
    print('wire',count,hashlib.sha256(arr.tobytes()).hexdigest())
    return image
cv2.imdecode=capture
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wire import Witness, attach
attach(tcp_server, Witness(dest/'packets'))
tcp_server.main()
