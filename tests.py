import os,tempfile,json,secrets
from unittest.mock import patch,Mock
tmp=tempfile.TemporaryDirectory()
os.environ.update(DEMO='0',SESSION_KEY=secrets.token_hex(),DATABASE=tmp.name+'/test',PANELS=tmp.name+'/providers')
import app as m,providers
from app import app,q,one,db
app.testing=True
with app.app_context():
 m.seed();q('update users set otp=?',m.pyotp.random_base32());db().commit()
 c=app.test_client()
 def user(n):
  with c.session_transaction() as s:s.update(uid=n,csrf='test')
 def post(op,**kw):return c.post('/action/'+op,data=dict(csrf='test',**kw))
 user(2)
 assert c.get('/Inventory').status_code==404 and c.post('/action/order').status_code==403
 assert post('order',customer=2,plan=1,label='bad').status_code==403
 assert post('assign',id=78,asset=78).status_code==403
 assert b'Nova Labs' not in c.get('/Requests').data
 post('order',customer=1,plan=1,label='sample')
 assert one('select status from jobs where id=79')[0]=='Pending'
 q('update users set quota=1 where id=2');db().commit()
 post('order',customer=1,plan=1,label='sample2')
 assert not one('select * from jobs where id=80')
 user(1)
 key=one('select id from assets where id>74 and kind="Pterodactyl"')
 if not key:key=[q("insert into assets(panel,kind,remote,name,seen) values('p','Pterodactyl','u','example',1)").lastrowid];db().commit()
 post('assign',id=79,asset=key[0])
 assert one('select status from jobs where id=79')[0]=='Active'
 cfg=dict(kind='Pterodactyl',url='https://panel.example',token='fake',user='test')
 open(os.environ['PANELS'],'w').write(json.dumps({'test':cfg}))
 with patch('providers.read',return_value={'data':[{'attributes':{'uuid':'a','name':'alpha'}}],'meta':{'pagination':{'total_pages':1}}}):post('sync',panel='test')
 with patch('providers.read',side_effect=TimeoutError):post('sync',panel='test')
 assert one("select seen from assets where panel='test'")[0]>0
 for k,payload in [('cPanel',dict(metadata={'result':1},data={'acct':[dict(user='a',domain='alpha')]})),('Proxmox',dict(data=[dict(id='a',name='alpha')]))]:
  with patch('providers.read',return_value=payload):assert providers.inventory(dict(cfg,kind=k))=={'a':'alpha'}
 with patch('providers.subprocess.run',return_value=Mock(stdout='[{"vpsid":"a","hostname":"alpha"}]')):assert providers.inventory(dict(cfg,kind='Virtualizor'))=={'a':'alpha'}
 print('Isolation, CSRF, quota, assignment, inventory fixtures and sync failure passed')
import re
user_id=1
with app.app_context():
 c=app.test_client()
 with c.session_transaction() as s:s.update(uid=1,csrf='test')
 r=c.post('/invite',data=dict(csrf='test',name='newpartner',cap='15'))
 token=re.search(b'<code>([^<]+)',r.data)[1].decode()
 c=app.test_client()
 assert c.get('/activate').status_code==200
 with c.session_transaction() as s:csrf=s['csrf']
 r=c.post('/activate',data=dict(csrf=csrf,token=token))
 k=re.search(b'<code>([^<]+)',r.data)[1].decode()
 pw=secrets.token_hex()
 data=dict(csrf=csrf,token=token,password=pw,repeat=pw,code=m.pyotp.TOTP(k).now())
 assert c.post('/activate',data=data).location=='/login'
 assert not one('select 1 from invites')
 c.get('/login')
 with c.session_transaction() as s:data['csrf']=s['csrf']
 assert c.post('/activate',data=data).location=='/activate'
 data['name']='newpartner';data['code']=m.pyotp.TOTP(k).now()
 assert c.post('/login',data=data).location=='/'
 assert c.get('/Resellers').status_code==404
 print('One-time invitation, login and reseller permissions passed')
with app.app_context():
 c=app.test_client()
 def who(n):
  with c.session_transaction() as s:s.update(uid=n,csrf='hi')
 who(2)
 assert c.get('/Services?id=1').status_code==200
 assert c.get('/Services?id=2').status_code==404
 assert c.post('/note/2',data=dict(body='bad',csrf='hi')).status_code==404
 assert c.post('/note/1',data=dict(body='only-me',csrf='hi')).status_code==302
 assert b'only-me' in c.get('/Services?id=1&tab=notes').data
 who(1)
 assert b'only-me' not in c.get('/Services?id=1&tab=notes').data
 c.post('/preferences',data=dict(op='display',brand='Studio Ops',density='compact',csrf='hi'))
 assert b'Studio Ops' in c.get('/Settings').data
 c.post('/preferences',data=dict(op='revoke',csrf='hi'))
 assert c.get('/Settings').location=='/login'
 print('Service isolation, private notes, preferences and sign-out passed')
