import os, json, uuid, sqlite3, time
import pika
from flask import Flask, request, jsonify
app=Flask(__name__)
def db():
 c=sqlite3.connect('/data/jobs.db',timeout=20); c.execute('CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, status TEXT)'); c.commit(); return c
def broker():
 c=pika.BlockingConnection(pika.ConnectionParameters(os.getenv('BROKER','rabbitmq'))); ch=c.channel(); ch.queue_declare(queue='dead',durable=True); ch.queue_declare(queue='jobs',durable=True,arguments={'x-dead-letter-exchange':'','x-dead-letter-routing-key':'dead'}); return c,ch
@app.post('/api/jobs')
def submit():
 p=request.get_json(silent=True)
 if not isinstance(p,dict) or not isinstance(p.get('order'),str) or not p['order'].strip(): return jsonify(error='order required'),400
 i=str(uuid.uuid4())
 with db() as d: d.execute('INSERT INTO jobs VALUES (?,?)',(i,'queued'))
 try:
  c,ch=broker(); ch.confirm_delivery(); ch.basic_publish('', 'jobs',json.dumps({'id':i,'order':p['order']}),properties=pika.BasicProperties(delivery_mode=2),mandatory=True); c.close()
 except Exception:
  with db() as d: d.execute('UPDATE jobs SET status=? WHERE id=?',('failed',i))
  return jsonify(error='publish failed',id=i),503
 print('PUBLISH',i,flush=True); return jsonify(id=i,status='queued'),202
@app.get('/api/jobs/<i>')
def status(i):
 with db() as d: r=d.execute('SELECT status FROM jobs WHERE id=?',(i,)).fetchone()
 return (jsonify(id=i,status=r[0]),200) if r else (jsonify(error='not found'),404)
@app.get('/')
def home():
 return '''<h1>Async Order Processing</h1><button onclick="submitJob()">Submit order</button><pre id="out"></pre><script>async function submitJob(){let r=await fetch('/api/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({order:'Sample order'})});let j=await r.json();let line=document.createElement('div');out.append(line);line.textContent=r.status+' '+JSON.stringify(j);if(!r.ok)return;let t=setInterval(async()=>{let s=await (await fetch('/api/jobs/'+j.id)).json();line.textContent=j.id+' '+s.status;if(['completed','failed'].includes(s.status))clearInterval(t)},500)}</script>'''
if __name__=='__main__': app.run(host='0.0.0.0',port=8080)
