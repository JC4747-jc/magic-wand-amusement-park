"""Test-only delayed replies after frame 155. Keep original server and sender files untouched."""
from pathlib import Path
import sys
target=Path.cwd()/'tcp_server.py'
sys.path[0]=str(target.parent)
src=target.read_text(encoding="utf-8")
for marker,extra in [
 ('      t_send0 = time.perf_counter()', '      if frame.frame_id > 155: time.sleep(0.065)'),
 ('      perf.record_recv(recv_ms)', '      arrival=time.time_ns()/1e6-timestamp'),
 ('      perf.record_decode(decode_ms)', '      print("[rx]",frame_id,timestamp,arrival,decode_ms)'),
 ('      perf.record_total(total_ms)', '      print("[tx]",frame.frame_id,frame.timestamp,total_inference_ms,total_ms,time.time_ns()/1e6-frame.timestamp)')]:
 assert src.count(marker)==1
 src=src.replace(marker,extra+chr(10)+marker)
exec(compile(src,str(target),"exec"),dict(__name__="__main__",__file__=str(target)))
