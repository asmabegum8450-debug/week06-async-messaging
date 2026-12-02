import json,time
from app import db,broker

def consume(ch,method,props,body):
 i=None
 try:
  p=json.loads(body); i=p['id']; assert isinstance(p['order'],str) and p['order'].strip()
  with db() as d:
   r=d.execute('SELECT status FROM jobs WHERE id=?',(i,)).fetchone()
   if not r: raise ValueError('unknown job')
   if r[0]=='completed':
    ch.basic_ack(method.delivery_tag); print('ACK duplicate',i,flush=True); return
   d.execute('UPDATE jobs SET status=? WHERE id=?',('processing',i))
  print('PROCESS',i,flush=True); time.sleep(4)
  with db() as d: d.execute('UPDATE jobs SET status=? WHERE id=?',('completed',i))
  ch.basic_ack(method.delivery_tag); print('ACK',i,flush=True)
 except (ValueError,KeyError,TypeError,AssertionError):
  if i:
   with db() as d: d.execute('UPDATE jobs SET status=? WHERE id=?',('failed',i))
  ch.basic_nack(method.delivery_tag,requeue=False); print('NACK DLQ',flush=True)
 except Exception:
  time.sleep(1); ch.basic_nack(method.delivery_tag,requeue=True); print('NACK retry',flush=True)
while True:
 try:
  c,ch=broker(); ch.basic_qos(prefetch_count=1); ch.basic_consume('jobs',consume,auto_ack=False); ch.start_consuming()
 except Exception as e: print(e,flush=True); time.sleep(2)
