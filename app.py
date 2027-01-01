import os,sqlite3,json,secrets,time,sys,getpass,datetime as dt
from flask import Flask,session,request,render_template,redirect,g,abort,flash
from werkzeug.security import generate_password_hash,check_password_hash
from providers import inventory
import pyotp
os.umask(0o077)
demo=os.getenv('DEMO')=='1'
app=Flask(__name__)
app.config.update(SECRET_KEY=secrets.token_hex() if demo else os.environ['SESSION_KEY'],SESSION_COOKIE_SECURE=not demo,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',PERMANENT_SESSION_LIFETIME=3600,MAX_CONTENT_LENGTH=32768)
path='sample.db' if demo else os.environ['DATABASE']
providers=['Pterodactyl','Virtualizor','cPanel','Proxmox']
def db():
 if 'db' not in g:
  g.db=sqlite3.connect(path,timeout=10);g.db.row_factory=sqlite3.Row
 return g.db
@app.teardown_request
@app.teardown_appcontext
def end(e):
 if "db" in g:g.pop("db").close()
def q(sql,*a):return db().execute(sql,a)
def one(sql,*a):return q(sql,*a).fetchone()
def now():return int(time.time())
def log(action):q('insert into events values(?,?,?)',session.get('uid',1),action,now())
@app.context_processor
def brandasset():
 return {'logo':'/static/logo.webp' if os.path.isfile('static/logo.webp') else '/static/logo.png'}
def init():
 db().executescript("""
 create table if not exists users(id integer primary key,name text unique,password text,otp text,quota integer,enabled integer default 1,last integer default -1);
 create table if not exists customers(id integer primary key,uid integer,name text,email text,unique(uid,email));
 create table if not exists plans(id integer primary key,name text unique,kind text,spec text,price integer,enabled integer default 1);
 create table if not exists jobs(id integer primary key,customer integer,plan integer,label text,status text,created integer,asset integer unique,price integer);
 create table if not exists assets(id integer primary key,panel text,kind text,remote text,name text,seen integer,unique(panel,remote));
 create table if not exists events(uid integer,action text,created integer);
 create table if not exists prefs(uid integer primary key,brand text,compact integer);
 create table if not exists notes(uid integer,job integer,body text,at integer);
 create table if not exists invites(hash text primary key,name text unique,quota integer,secret text,expires integer);
 create table if not exists attempts(at integer);
 create table if not exists panels(name text primary key,updated integer);
 """)
 if not any(row[1]=='epoch' for row in q('pragma table_info(users)')):q('alter table users add column epoch integer not null default 0')
 db().commit()
def newuser(name,pw,key,cap):
 q('insert into users(name,password,otp,quota) values(?,?,?,?)',name,generate_password_hash(pw),key,cap)
def seed():
 init()
 if one('select * from users'):return
 for n in ['Owner','Vertex Hosting','Nova Labs','Pixel Works','Atlas Cloud']:newuser(n,secrets.token_hex(),'',40)
 for i,k in enumerate(providers):
  q('insert into panels values(?,?)',k,now()-300)
  q('insert into plans(name,kind,spec,price) values(?,?,?,?)',['Minecraft Pro','Ryzen VPS','Web Business','Cloud Compute'][i],k,['8 GB RAM','4 vCPU · 8 GB','50 GB SSD','2 vCPU · 4 GB'][i],[699,1299,499,799][i]*100)
 for i in range(20):q('insert into customers(uid,name,email) values(?,?,?)',2+i%4,['Northstar','Skyblock','Zenith','Orbit','Apex'][i//4]+' '+str(i%4+1),f'team{i}@example.org')
 for i in range(78):
  k=(i*7+i//4)%4;t=now()-int(2490000*(1-(i/77)**1.6))-((77-i)%8)*5000
  q('insert into assets values(?,?,?,?,?,?)',i+1,providers[k],providers[k],str(i+1),'Node '+str(i+1),now())
  q('insert into jobs(customer,plan,label,status,created,asset,price) values(?,?,?,?,?,?,?)',1+i%20,k+1,['survival','vps','web','compute'][k]+'-'+str(100+i),'Active' if i<74 else 'Pending',t,i+1 if i<74 else None,[699,1299,499,799][k]*100)
  q('insert into events values(?,?,?)',2+i%4,'Submitted request #'+str(i+1),t)
 db().commit()
if demo:
 with app.app_context():seed()
def config():
 if demo:return {k:{'kind':k} for k in providers}
 return json.load(open(os.environ['PANELS']))
@app.before_request
def guard():
 if request.endpoint!="static":setup_oauth()
 if request.endpoint=='static':return
 session.setdefault('csrf',secrets.token_hex(24))
 if request.method=='POST' and request.form.get('csrf')!=session['csrf']:abort(403)
 g.user=one('select * from users where id=? and enabled=1',session.get('uid'))
 if g.user and session.get("epoch",0)!=g.user["epoch"]:session.clear();return redirect("/login")
 g.admin=bool(g.user and owner8(g.user['id']))
 g.off8=bool(g.user and off8(g.user['id']))
 if not g.user and request.endpoint not in ('login','activate','discord_start','discord_callback','discord_verify'):return redirect('/login')
 if request.endpoint=='act' and request.view_args.get('op')=='logout' and session.get('sid9'):
  q('delete from session9 where sid=?',digest(session['sid9']));db().commit();session.clear();return redirect('/login')
 resp9=profile9()
 if resp9:return resp9
 run9()
@app.after_request
def protect(r):
 r.headers.update({'Cache-Control':'no-store','Content-Security-Policy':"default-src 'self'; img-src 'self' https://cdn.discordapp.com; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'",'Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff'})
 return r
import hashlib
# Obrix reseller V4
from urllib.parse import urlencode
from urllib.request import Request,build_opener,HTTPRedirectHandler
class NoRedirect(HTTPRedirectHandler):
 def redirect_request(self,*args):return None
discord_id=os.environ.get('RESELLER_DISCORD_ID','')
discord_secret=os.environ.get('RESELLER_DISCORD_SECRET','')
discord_url='https://reseller.obrix.cloud/oauth/discord/callback'
oauth_on=bool(discord_id and discord_secret and not demo)
def owner8(uid):
 return uid==1 or bool(one('select 1 from owner8 where uid=?',uid))
def off8(uid):
 return bool(one('select 1 from off8 where uid=?',uid))
def confirm8(u):
 q('delete from attempts where at<?',now()-300)
 if one('select count(*) from attempts')[0]>=30:abort(429)
 if not check_password_hash(u['password'],request.form.get('current','')):
  q('insert into attempts values(?)',now());db().commit();flash('Check your current password.');return False
 if not off8(u['id']):
  step=check4(u)
  if not step:return False
  q('update users set last=? where id=?',step,u['id'])
 return True
def fresh8():
 q('begin immediate')
 u=one('select * from users where id=? and enabled=1 and epoch=?',g.user['id'],session.get('epoch'))
 if not u or demo:abort(403)
 return u
@app.post('/security8')
def security8():
 u=fresh8();uid=u['id'];op=request.form.get('op')
 if not confirm8(u):return redirect('/Settings')
 if op=='disable' and not off8(uid):
  q('insert into off8 values(?)',uid)
  q('update users set otp=? where id=?',pyotp.random_base32(),uid)
  log('Disabled authenticator MFA')
 elif op=='setup' and off8(uid):
  key=pyotp.random_base32()
  q('insert or replace into enroll8 values(?,?,?,?)',uid,key,now()+600,digest(session['csrf']))
  db().commit()
  return render_template('main.html',page='Enroll8',key=key)
 elif op=='enable' and off8(uid):
  row=one('select secret from enroll8 where uid=? and expires>? and sid=?',uid,now(),digest(session['csrf']))
  code=request.form.get('code','').strip()
  if not row or not code.isascii() or not code.isdigit() or not pyotp.TOTP(row[0]).verify(code):
   q('insert into attempts values(?)',now());db().commit()
   flash('Invalid or expired code. Restart setup in Settings.');return redirect('/Settings')
  q('delete from off8 where uid=?',uid)
  q('update users set otp=?,last=? where id=?',row[0],now()//30,uid)
  log('Enabled authenticator MFA')
 else:abort(400)
 q('delete from enroll8 where uid=?',uid)
 q('delete from flow4 where uid=?',uid)
 q('update users set epoch=epoch+1 where id=?',uid)
 db().commit();session.clear();flash('Security updated. Sign in again.');return redirect('/login')
@app.post('/owner8')
def owners8():
 u=fresh8()
 if not owner8(u['id']):abort(403)
 if not confirm8(u):return redirect('/Settings')
 if request.form.get('revoke'):
  q('delete from invites where hash in (select token from invite8 where creator=?)',u['id'])
  q('delete from invite8 where creator=?',u['id']);log('Revoked outstanding owner invitations');db().commit()
  flash('Your pending owner invitations were cancelled.');return redirect('/Settings')
 name=request.form.get('name','').strip()
 if not 1<=len(name)<=60 or one('select 1 from users where name=? collate nocase',name):
  flash('Choose an unused account name.');return redirect('/Settings')
 token=secrets.token_urlsafe(32)
 q('delete from invites where expires<=? or name=? collate nocase',now(),name)
 q('delete from invite8 where token not in (select hash from invites)')
 q('insert into invites values(?,?,?,?,?)',digest(token),name,40,pyotp.random_base32(),now()+1800)
 q('insert into invite8 values(?,?)',digest(token),u['id'])
 log('Invited owner '+name);db().commit()
 return render_template('main.html',page='Issued',issued=token,account=name,owner_invite=True)

def setup_oauth():
 q('create table if not exists owner8(uid integer primary key)')
 q('create table if not exists invite8(token text primary key,creator integer)')
 q('create table if not exists off8(uid integer primary key)')
 q('create table if not exists enroll8(uid integer primary key,secret text,expires integer,sid text)')
 q('create table if not exists avatar7(did text primary key, url text not null)')
 q('create table if not exists discord4(uid integer primary key, did text unique not null, label text not null)')
 q('create table if not exists flow4(id text primary key, exp integer, uid integer, epoch integer, did text,label text)')
 db().commit()
@app.context_processor
def discord_view():
 linked=one('select d.label,a.url from discord4 d left join avatar7 a on a.did=d.did where d.uid=?',g.user['id']) if g.get('user') else None
 return dict(discord_on=oauth_on,discord_link=linked)
@app.get('/oauth/discord')
def discord_start():
 if not oauth_on:abort(404)
 if g.off8:return fail4('Enable MFA before linking Discord.')
 state=secrets.token_urlsafe(32)
 session.pop('pending6',None);session.pop('ticket4',None);session['oauth4']=state
 q('delete from flow4 where exp<=?',now())
 q('insert into flow4 values(?,?,?,?,null,null)',digest(state),now()+300,g.user['id'] if g.user else None,g.user['epoch'] if g.user else None)
 db().commit()
 return redirect('https://discord.com/oauth2/authorize?'+urlencode(dict(client_id=discord_id,redirect_uri=discord_url,response_type='code',scope='identify',state=state,prompt='consent')))
def discord_api(endpoint,**kw):
 req=Request('https://discord.com/api/v10/'+endpoint,**kw)
 req.add_header('User-Agent','ObrixCloud/6.0 (+https://obrix.cloud)')
 req.add_header('Accept','application/json')
 with build_opener(NoRedirect).open(req,timeout=8) as res:return json.load(res)
def fail4(message):
 flash(message)
 return redirect('/Settings' if g.user else '/login')
@app.get('/oauth/discord/callback')
def discord_callback():
 state=session.pop('oauth4','')
 if not oauth_on or not state or not secrets.compare_digest(state.encode(),request.args.get('state','').encode()):abort(403)
 q('begin immediate')
 flow=one('select * from flow4 where id=? and exp>? and did is null',digest(state),now())
 if not flow or flow['uid']!=session.get('uid'):abort(403)
 q('delete from flow4 where id=?',digest(state));db().commit()
 if not request.args.get('code'):return fail4('Discord sign-in canceled.')
 try:
  token=discord_api('oauth2/token',data=urlencode(dict(client_id=discord_id,client_secret=discord_secret,grant_type='authorization_code',code=request.args['code'],redirect_uri=discord_url)).encode())
  profile=discord_api('users/@me',headers={'Authorization':'Bearer '+token['access_token']})
  did=profile['id'];label=profile['username']
  if not did.isdigit() or not label:raise ValueError()
  import re
  av=profile.get('avatar') or ''
  session['av7']=[did,'https://cdn.discordapp.com/avatars/'+did+'/'+av+'.png?size=80' if re.fullmatch(r'(?:a_)?[0-9a-f]{32}',av) else '']
 except Exception as e:
  status=getattr(e,'code',None)
  app.logger.warning('Discord OAuth failed (%s)',status or type(e).__name__)
  return fail4({401:'Discord rejected the credentials. Ask the owner to check the application ID and secret.',429:'Discord is busy. Wait a minute and try again.',400:'Authorization expired or the redirect URL differs. Restart Discord sign-in.'}.get(status,'Could not reach Discord. Try again or sign in with your password.'))
 if flow['uid'] is None:
  user=one('select u.* from users u join discord4 d on u.id=d.uid where d.did=? and u.enabled=1',did)
  if not user:
   session['pending6']=[did,label,now()+300]
   return redirect('/login')
 else:
  user=g.user
  if not user or user['epoch']!=flow['epoch']:abort(403)
 if off8(user['id']):return fail4('Discord sign-in is paused. Sign in with your password and enable MFA in Settings.')
 ticket=secrets.token_urlsafe(32)
 session['ticket4']=ticket
 q('insert into flow4 values(?,?,?,?,?,?)',digest(ticket),now()+300,user['id'],user['epoch'],did,label)
 db().commit()
 return redirect('/oauth/verify')
@app.route('/oauth/verify',methods=['GET','POST'])
def discord_verify():
 if not oauth_on:abort(404)
 if request.method=='POST' and request.form.get('cancel6'):
  q('delete from flow4 where id=?',digest(session.pop('ticket4','')));db().commit()
  return redirect('/Settings' if g.user else '/login')
 if request.method=='POST':q('begin immediate')
 flow=one('select * from flow4 where id=? and exp>? and did is not null',digest(session.get('ticket4','')),now())
 if not flow:return fail4('This confirmation expired. Start Discord sign-in again.')
 if off8(flow['uid']):return fail4('Enable MFA in Settings first.')
 if g.user and g.user['id']!=flow['uid']:abort(403)
 av=session.get('av7') or ['','']
 avatar7=av[1] if av[0]==flow['did'] else ''
 if request.method=='GET':return render_template('main.html',page='Verify',label=flow['label'],avatar7=avatar7,wait6=max(0,(g.user['last']+1)*30-now()) if g.user else 0)
 u=one('select * from users where id=? and epoch=? and enabled=1',flow['uid'],flow['epoch'])
 if not u:abort(403)
 step=check4(u)
 if not step:return redirect('/oauth/verify')
 if g.user:
  if one('select 1 from discord4 where uid=? or did=?',u['id'],flow['did']):return fail4('An account is already linked.')
  q('insert into discord4 values(?,?,?)',u['id'],flow['did'],flow['label'])
  log('Connected Discord');flash('Discord connected. You can now sign in with Discord and your authenticator.')
 elif not one('select 1 from discord4 where uid=? and did=?',u['id'],flow['did']):abort(403)
 else:
  session.clear();session.permanent=True;session.update(uid=u['id'],epoch=u['epoch']);log('Signed in with Discord')
 q('update users set last=? where id=?',step,u['id'])
 q('insert or replace into avatar7 values(?,?)',flow['did'],avatar7)
 q('update discord4 set label=? where did=?',flow['label'],flow['did'])
 session.pop('av7',None)
 q('delete from flow4 where uid=?',u['id']);db().commit()
 session.pop('ticket4',None)
 return redirect('/Settings' if g.user else '/')
def check4(u):
 q('delete from attempts where at<?',now()-300)
 if one('select count(*) from attempts')[0]>=30:abort(429)
 step=now()//30
 code=request.form.get('code','').strip()
 if u['last']>=step:
  flash('Wait for the next code in your authenticator app.');return
 if not (len(code)==6 and code.isascii() and code.isdigit()):code=''
 if u['last']<step and pyotp.TOTP(u['otp']).verify(code,for_time=step*30):return step
 q('insert into attempts values(?)',now());db().commit()
 flash('Enter a fresh authenticator code. A code can only be used once.')
@app.post('/oauth/unlink')
def discord_unlink():
 q('begin immediate')
 u=one('select * from users where id=? and enabled=1',g.user['id'])
 if not u or u['epoch']!=session.get('epoch'):abort(403)
 if off8(u['id']):
  if not confirm8(u):return redirect('/Settings')
  step=now()//30
 else:
  step=check4(u)
  if not step:return redirect('/Settings')
 q('delete from avatar7 where did in (select did from discord4 where uid=?)',u['id']);q('delete from discord4 where uid=?',u['id']);q('delete from flow4 where uid=?',u['id'])
 q('update users set epoch=epoch+1,last=? where id=?',step,u['id']);log('Disconnected Discord');db().commit()
 session.clear();return redirect('/login')

def digest(s):return hashlib.sha256(s.encode()).hexdigest()
@app.route('/activate',methods=['GET','POST'])
def activate():
 if demo:return redirect('/login')
 if request.method=='POST':
  token=request.form.get('token','').strip()
  q('begin immediate')
  r=one("select * from invites where hash=? and expires>?",digest(token),now())
  if not r:
   flash('Invitation invalid or expired. Request a new one.');return redirect('/activate')
  if 'password' in request.form:
   pw=request.form['password']
   if len(pw)>=14 and pw==request.form.get('repeat') and pyotp.TOTP(r['secret']).verify(request.form.get('code','').strip()):
    inv=one('select creator from invite8 where token=?',r['hash'])
    if inv and (not owner8(inv[0]) or not one('select 1 from users where id=? and enabled=1',inv[0])):abort(403)
    newuser(r['name'],pw,r['secret'],r['quota'])
    if inv:
     oid=one('select id from users where name=?',r['name'])[0]
     q('insert into owner8 values(?)',oid);q('delete from invite8 where token=?',r['hash'])
     q('insert into events values(?,?,?)',oid,'Activated owner account',now())
    q('delete from invites where hash=?',r['hash']);db().commit()
    session.clear();flash('Account activated. Sign in with your account name.');return redirect('/login')
   flash('Check the passwords and authenticator code.')
  return render_template('main.html',page='Activate',token=token,key=r['secret'])
 return render_template('main.html',page='Activate')
@app.post('/invite')
def invite():
 if not g.admin or demo:abort(403)
 name=request.form.get('name','').strip()
 try:cap=int(request.form['cap'])
 except (ValueError,KeyError):abort(400)
 q('begin immediate')
 if not 0<cap<=100000 or not 1<=len(name)<=60 or one('select 1 from users where name=? collate nocase',name):
  flash('Choose a unique name and a positive quota.');return redirect('/Resellers')
 token=secrets.token_urlsafe(32)
 q('delete from invites where expires<=? or name=? collate nocase',now(),name)
 q('insert into invites values(?,?,?,?,?)',digest(token),name,cap,pyotp.random_base32(),now()+1800)
 log('Invited '+name);db().commit()
 return render_template('main.html',page='Issued',issued=token,account=name)

@app.post('/oauth/clear')
def clear6():
 session.pop('pending6',None)
 return redirect('/login')
@app.route('/login',methods=['GET','POST'])
def login():
 if g.user:return redirect('/')
 if request.method=='POST':
  q('begin immediate');q('delete from attempts where at<?',now()-300)
  if one('select count(*) from attempts')[0]>=30:abort(429)
  r=one('select * from users where name=? and enabled=1',request.form.get('name'))
  step=now()//30
  if r and (demo or (check_password_hash(r['password'],request.form.get('password','')) and (off8(r['id']) or (r['last']<step and request.form.get('code','').isascii() and pyotp.TOTP(r['otp']).verify(request.form.get('code','').strip(),for_time=step*30))))):
   pending6=session.get('pending6');av7=session.get('av7')
   session.clear();session.permanent=True;session['uid']=r['id'];session['epoch']=r['epoch'];q('update users set last=? where id=?',step,r['id']);log('Signed in')
   if pending6 and pending6[2]>now() and not off8(r['id']):
    session['av7']=av7
    ticket=secrets.token_urlsafe(32)
    session['ticket4']=ticket
    q('insert into flow4 values(?,?,?,?,?,?)',digest(ticket),pending6[2],r['id'],r['epoch'],pending6[0],pending6[1])
    db().commit();return redirect('/oauth/verify')
   db().commit();return redirect('/')
  q('insert into attempts values(?)',now());db().commit();flash('Check your account, password and current code.')
 pending6=session.get('pending6')
 return render_template('main.html',page='Login',demo=demo,pending6=pending6[1] if pending6 and pending6[2]>now() else None)
def field(n):
 v=request.form.get(n,'').strip()
 if not 0<len(v)<=120:raise ValueError()
 return v
@app.post('/action/<op>')
def act(op):
 if op=='logout':session.clear();return redirect('/login')
 if op not in ['customer','order','cancel'] and not g.admin:abort(403)
 uid=g.user['id']
 back=request.form.get('back','')
 try:
  if op=='sync':
   name=field('panel');c=config()[name]
   if demo:raise ValueError('Demo inventory is fixed.')
   try:items=inventory(c)
   except Exception:flash('Sync failed. Check provider access and permissions. Previous inventory retained.');return redirect('/Connections')
  q('begin immediate')
  if op=='sync':
   q('update assets set seen=0 where panel=?',name)
   for key,title in items.items():q('insert into assets(panel,kind,remote,name,seen) values(?,?,?,?,?) on conflict(panel,remote) do update set name=excluded.name,seen=excluded.seen',name,c['kind'],key,title,now())
   q('insert or replace into panels values(?,?)',name,now());msg=f'Synced {name} · {len(items)} resources'
  elif op=='customer':
   if g.admin:uid=int(field('owner'))
   if not one('select 1 from users where id=? and enabled=1',uid) or '@' not in field('email'):raise ValueError()
   q('insert into customers(uid,name,email) values(?,?,?)',uid,field('name'),field('email').lower());msg='Added customer '+field('name')
  elif op=='order':
   r=one('select u.* from customers c join users u on u.id=c.uid where c.id=? and u.enabled=1',field('customer'))
   p=one('select * from plans where id=? and enabled=1',field('plan'))
   if not r or not p or (not g.admin and r['id']!=uid):abort(403)
   if one("select count(*) from jobs j join customers c on c.id=j.customer where c.uid=? and status in ('Active','Pending')",r['id'])[0]>=r['quota']:raise ValueError()
   q('insert into order9 values(?)',field('orderref'))
   num=q("insert into jobs(customer,plan,label,status,created,price) values(?,?,?,'Pending',?,?)",field('customer'),p['id'],field('label'),now(),p['price']).lastrowid;start9(num);msg='Submitted request #'+str(num)
  elif op in ('assign','cancel','decline'):
   j=one("select j.*,c.uid,p.kind from jobs j join customers c on j.customer=c.id join plans p on p.id=j.plan where j.id=? and status='Pending'",field('id'))
   if not j or (not g.admin and j['uid']!=uid):abort(403)
   if one('select 1 from queue9 where job=?',j['id']):raise ValueError()
   if op=='assign':
    a=one('select * from assets where id=? and kind=? and seen>0',field('asset'),j['kind'])
    if not a or one('select 1 from pool9 where asset=?',a['id']) or not one('select 1 from users where id=? and enabled=1',j['uid']):raise ValueError()
    q("update jobs set status='Active',asset=? where id=?",a['id'],j['id'])
   else:q('update jobs set status=? where id=?','Cancelled' if op=='cancel' else 'Declined',j['id'])
   note9(j['uid'],op.title()+' · request #'+str(j['id']))
   msg=op.title()+' · request #'+field('id')
  elif op=='plan':
   import decimal
   price=int(decimal.Decimal(field('price'))*100)
   if field('kind') not in providers or not 0<=price<10**11:raise ValueError()
   q('insert into plans(name,kind,spec,price) values(?,?,?,?)',field('name'),field('kind'),field('spec'),price);msg='Created plan '+field('name')
  elif op=='toggle':
   table='users' if field('table')=='users' else 'plans'
   if table=='users':
    target=int(field('id'))
    if target<=1 or target==uid or (owner8(target) and uid!=1):abort(403)
    q('delete from invites where hash in (select token from invite8 where creator=?)',target)
   if table=='users':q('update users set epoch=epoch+1 where id=?',int(field('id')))
   q('update '+table+' set enabled=1-enabled where id=?',int(field('id')));msg='Changed availability · '+table+' #'+field('id')
  elif op=='quota':
   if not 0<=int(field('cap'))<=100000:raise ValueError()
   q('update users set quota=? where id=?',int(field('cap')),field('id'));msg='Updated quota #'+field('id')
  else:abort(404)
  log(msg);db().commit();flash(msg)
 except (ValueError,KeyError,sqlite3.IntegrityError,ArithmeticError):
  db().rollback();flash('Cannot save. Check values, duplicates, quota and available inventory.')
 return redirect('/'+back if back in pages else '/')
def scoped(jid):
 r=one("""select j.*,c.uid,c.name client,u.name owner,p.name planname,p.spec,p.kind,a.name resource,a.panel,a.seen,a.remote from jobs j join customers c on j.customer=c.id join users u on u.id=c.uid join plans p on p.id=j.plan left join assets a on a.id=j.asset where j.id=? and j.status='Active'""",jid)
 if not r or not (g.admin or r['uid']==g.user['id']):abort(404)
 return r
@app.post('/preferences')
def preferences():
 uid=g.user['id'];op=request.form.get('op')
 q('begin immediate')
 if op=='display':
  name=request.form.get('brand','').strip()
  if len(name)>38:abort(400)
  q('insert or replace into prefs values(?,?,?)',uid,name,int(request.form.get('density')=='compact'))
  log('Updated display preferences')
 elif op=='revoke':
  q('update users set epoch=epoch+1 where id=?',uid)
  log('Signed out all devices');db().commit();session.clear();return redirect('/login')
 else:abort(400)
 db().commit();flash('Preferences saved');return redirect('/Settings')
@app.post('/note/<int:jid>')
def addnote(jid):
 scoped(jid)
 body=request.form.get('body','').strip()
 if not 0<len(body)<=800:abort(400)
 q('insert into notes values(?,?,?,?)',g.user['id'],jid,body,now());log('Added private note #'+str(jid));db().commit()
 return redirect('/Services?id='+str(jid)+'&tab=notes')

import re,threading,fcntl,decimal,copy
from flask import jsonify
from urllib.parse import urlsplit
from pathlib import Path
PAGES9={'Wallet':'layers','Reports':'activity','Tickets':'list-checks','Inbox':'clock-3','Security':'shield-check','Branding':'settings-2','Automation':'server','Team':'users'}
PERM9=['support','announcements','reports','inventory']
def cfg9():
 p=Path(os.getenv('OBRIX9_CONFIG','/etc/obrix-reseller-v9.json'))
 try:
  c=json.loads(p.read_text()) if p.exists() else {}
  if not isinstance(c,dict) or any(not isinstance(c.get(k,{}),dict) for k in ('domains','panels','templates')):raise ValueError()
  return c
 except (OSError,ValueError):
  app.logger.error('V9 integration settings unreadable or invalid')
  return {}
def init9():
 db().executescript("""
 create table if not exists order9(ref text primary key);
 create table if not exists cash9(id integer primary key,uid integer,amount integer,kind text,note text,job integer,created integer,ref text unique);
 create table if not exists ticket9(id integer primary key,uid integer,title text,state text,created integer);
 create table if not exists reply9(id integer primary key,ticket integer,uid integer,body text,created integer);
 create table if not exists notice9(id integer primary key,uid integer,body text,created integer,sent integer default 0);
 create table if not exists read9(uid integer primary key,last integer);
 create table if not exists role9(uid integer primary key,title text,permissions text);
 create table if not exists brand9(uid integer primary key,name text,logo text,color text,domain text);
 create table if not exists session9(sid text primary key,uid integer,agent text,seen integer,epoch integer);
 create table if not exists pool9(asset integer primary key,plan integer);
 create table if not exists plan9(plan integer primary key,mode text);
 create table if not exists lease9(job integer primary key,due integer,renew integer,state text,reminded integer default 0);
 create table if not exists queue9(job integer primary key,state text,created integer);
 create table if not exists sample9(job integer,at integer,cpu real,ram integer,disk integer,primary key(job,at));
 """)
def allowed9(k):
 return g.admin or k in g.perms9
def note9(uid,body):
 q('insert into notice9(uid,body,created) values(?,?,?)',uid,body,now())
def bal9(uid):
 return one("select coalesce(sum(amount),0) from cash9 where uid=? and kind!='Expense'",uid)[0]
def move9(uid,value,kind,note,ref,job=None):
 if value<0 and kind!='Expense' and bal9(uid)<-value:raise ValueError('Insufficient balance')
 q('insert into cash9(uid,amount,kind,note,created,ref,job) values(?,?,?,?,?,?,?)',uid,value,kind,note,now(),ref,job)
def profile9():
 init9()
 domain=request.host.split(':')[0].lower()
 bid=cfg9().get('domains',{}).get(domain)
 g.domain9=one('select * from brand9 where domain=? and uid=?',domain,bid) if bid else None
 g.perms9=[];g.brand9=None;g.unread9=0
 if g.user:
  uid=g.user['id']
  role=one('select * from role9 where uid=?',uid)
  if role:g.perms9=role['permissions'].split(',')
  sid=session.get('sid9')
  if not sid:
   sid=secrets.token_hex(24);session['sid9']=sid
   q('insert into session9 values(?,?,?,?,?)',digest(sid),uid,request.user_agent.string[:160],now(),g.user['epoch'])
  elif not one('select 1 from session9 where sid=? and uid=? and epoch=?',digest(sid),uid,g.user['epoch']):
   session.clear();return redirect('/login')
  else:q('update session9 set seen=? where sid=? and seen<?',now(),digest(sid),now()-60)
  g.sid9=digest(sid)
  g.unread9=one('select count(*) from notice9 where uid in (0,?) and id>coalesce((select last from read9 where uid=?),0)',uid,uid)[0]
  g.brand9=one('select * from brand9 where uid=?',uid)
  db().commit()
def post9(url,payload=None,key=None):
 if not re.fullmatch(r'https://[a-zA-Z0-9.-]+(?::[0-9]+)?/[^\s]+',url):raise ValueError()
 headers={'Accept':'application/json','Content-Type':'application/json','User-Agent':'ObrixReseller/9'}
 if key:headers['Authorization']='Bearer '+key
 req=Request(url,data=None if payload is None else json.dumps(payload).encode(),headers=headers)
 with build_opener(NoRedirect).open(req,timeout=7) as res:return json.loads(res.read(1048576) or b'{}')
def p9(panel):
 return cfg9()['panels'][panel]
def remote9(asset,op='resources',data=None):
 c=p9(asset['panel']);rid=str(int(asset['remote']))
 base=c['url'].rstrip('/')+'/api/'
 path9=base+'application/servers/'+rid
 if op in ('suspend','unsuspend'):return post9(path9+'/'+op,{},c['application'])
 ident=post9(path9,None,c['application'])['attributes']['identifier']
 if not re.fullmatch('[a-zA-Z0-9-]+',ident):raise ValueError()
 if op=='console':return c['url'].rstrip('/')+'/server/'+ident
 return post9(base+'client/servers/'+ident+'/'+op,data,c['client'])
def start9(jid):
 j=one('select j.*,c.uid,p.kind,m.mode from jobs j join customers c on j.customer=c.id join plans p on p.id=j.plan left join plan9 m on m.plan=j.plan where j.id=?',jid)
 uid=j['uid'];note9(uid,f'Order #{jid} received')
 if uid!=1:note9(1,f'New request #{jid} from account #{uid}')
 if request.form.get('auto9')!='yes':return
 if j['price']<0 or j['mode'] not in ('pool','create') or bal9(uid)<j['price']:return
 if j['mode']=='pool':
  a=one('select a.id from pool9 s join assets a on a.id=s.asset where s.plan=? and a.kind=? and a.seen>? and not exists(select 1 from jobs where asset=a.id)',j['plan'],j['kind'],now()-3600)
  if not a:return
  q("update jobs set asset=?,status='Active' where id=?",a['id'],jid)
  q('delete from pool9 where asset=?',a['id'])
  q("insert into lease9 values(?,?,1,'Active',0)",jid,now()+2592000)
  note9(uid,f'Service #{jid} assigned from reserved inventory')
 else:
  if j['kind']!='Pterodactyl' or str(j['plan']) not in cfg9().get('templates',{}):return
  template=cfg9()['templates'][str(j['plan'])]
  if str(uid) not in cfg9().get('panels',{}).get(template.get('panel'),{}).get('users',{}):return
  q("insert into queue9 values(?,'Waiting',?)",jid,now())
 move9(uid,-j['price'],'Order',j['label'],'order:'+str(jid),jid)
def worker9():
 cfg=cfg9()
 for r in q("select * from queue9 where state='Waiting' limit 3").fetchall():
  jid=r['job']
  if q("update queue9 set state='Sending',created=? where job=? and state='Waiting'",now(),jid).rowcount!=1:db().commit();continue
  db().commit()
  try:
   j=one('select j.*,c.uid,u.enabled from jobs j join customers c on c.id=j.customer join users u on u.id=c.uid where j.id=?',jid)
   if not j['enabled'] or j['status']!='Pending':raise ValueError()
   t=cfg['templates'][str(j['plan'])];panel=t['panel'];c=p9(panel)
   body=copy.deepcopy(t['body']);body.update(name=j['label'],external_id='obrix-'+str(jid),user=int(c['users'][str(j['uid'])]))
   remote=post9(c['url'].rstrip('/')+'/api/application/servers',body,c['application'])['attributes']
   q('begin immediate')
   aid=q("insert into assets(panel,kind,remote,name,seen) values(?,'Pterodactyl',?,?,?)",panel,str(remote['id']),j['label'],now()).lastrowid
   q("update jobs set status='Active',asset=? where id=?",aid,jid)
   q("insert into lease9 values(?,?,1,'Active',0)",jid,now()+2592000)
   q('delete from queue9 where job=?',jid);note9(j['uid'],f'Service #{jid} deployed');db().commit()
  except Exception:
   db().rollback();q("update queue9 set state='Check provider' where job=?",jid);note9(1,f'Check provider for order #{jid} before refunding');db().commit()
 for r in q("select l.*,u.enabled,c.uid,j.price,a.panel,a.remote,a.kind from lease9 l join jobs j on j.id=l.job join assets a on a.id=j.asset join customers c on c.id=j.customer join users u on u.id=c.uid where l.due<=? and l.state='Active' and j.status='Active'",now()+259200).fetchall():
  jid=r['job'];uid=r['uid']
  q('begin immediate')
  if not one("select 1 from lease9 where job=? and due=? and state='Active'",jid,r['due']):db().rollback();continue
  if r['due']>now():
   if not r['reminded']:note9(uid,f'Service #{jid} renews within 72 hours');q('update lease9 set reminded=1 where job=?',jid)
  elif r['enabled'] and r['renew'] and bal9(uid)>=r['price']:
   move9(uid,-r['price'],'Renewal','30-day renewal',f"renew:{jid}:{r['due']}",jid)
   q('update lease9 set due=?,reminded=0 where job=?',now()+2592000,jid);note9(uid,f'Renewed service #{jid}')
  else:
   state='Expired'
   if r['kind']=='Pterodactyl' and cfg.get('panels',{}).get(r['panel'],{}).get('suspend') is True:
    q("update lease9 set state='Checking' where job=?",jid);db().commit()
    try:remote9(r,'suspend');state='Suspended'
    except Exception:state='Check provider'
   q('update lease9 set state=? where job=?',state,jid);note9(uid,f'Service #{jid} · {state}')
  db().commit()
 hook=cfg.get('webhook','')
 if re.fullmatch(r'https://discord.com/api/webhooks/[0-9]+/[\w.-]+',hook):
  for n in q('select * from notice9 where sent=0 and created>? limit 10',now()-86400).fetchall():
   try:post9(hook,{'content':f"Obrix · Account {n['uid']} · {n['body']}",'allowed_mentions':{'parse':[]}})
   except Exception:break
   q('update notice9 set sent=1 where id=?',n['id']);db().commit()
def context9(page):
 uid=g.user['id'];all9=g.admin or allowed9('reports')
 def rows(sql,*args):return q(sql,*args).fetchall()
 ledger=[] if page not in ("Wallet","Reports") else rows('select l.*,u.name from cash9 l join users u on u.id=l.uid where ? or uid=? order by l.id desc',int(g.admin or (page=='Reports' and all9)),uid)
 tk=[] if page!="Tickets" else rows('select t.*,u.name from ticket9 t join users u on u.id=t.uid where ? or t.uid=? order by t.id desc',int(allowed9('support')),uid)
 notices=rows('select * from notice9 where uid in (0,?) order by id desc limit 100',uid)
 sessions=[] if page!="Security" else rows('select * from session9 where uid=? and epoch=? and seen>? order by seen desc',uid,g.user['epoch'],now()-3600)
 leases=rows('select l.*,j.label,j.price,c.uid from lease9 l join jobs j on j.id=l.job join customers c on c.id=j.customer where ? or c.uid=?',int(g.admin),uid)
 sales=sum(-x['amount'] for x in ledger if x['kind'] in ('Order','Renewal','Refund'))
 costs=sum(-x['amount'] for x in ledger if x['kind']=='Expense')
 timeline=[]
 for d in range(13,-1,-1):
  day=now()//86400-d
  timeline.append((dt.datetime.fromtimestamp(day*86400,dt.timezone.utc).strftime('%d %b'),sum(-x['amount'] for x in ledger if x['created']//86400==day and x['kind'] in ('Order','Renewal','Refund'))))
 return dict(extra9=PAGES9,auto9={x[0] for x in rows("select plan from plan9 where mode!='manual'")},allowed9=allowed9,perms=PERM9,ledger=ledger,balance=bal9(uid),sales=sales,costs=costs,timeline=timeline,peak=max([1]+[v for k,v in timeline]),tk=tk,replies=lambda tid:rows('select r.*,u.name from reply9 r join users u on u.id=r.uid where ticket=? order by r.id',tid),notices=notices,sessions=sessions,leases=leases,roles=rows('select r.*,u.name from role9 r join users u on u.id=r.uid') if g.admin else [],queue9=rows('select * from queue9') if g.admin else [],rules=rows('select * from plan9') if g.admin else [],pool=rows('select * from pool9') if g.admin else [],bal9=bal9,nonce9=lambda:secrets.token_hex(16),owner8=owner8,controls9=lambda j:j['kind']=='Pterodactyl' and j['panel'] in cfg9().get('panels',{}),alerts9=bool(cfg9().get('webhook')) if g.admin else False)
@app.get('/receipt9/<int:i>')
def invoice9(i):
 r=one("select l.*,u.name,b.name brand from cash9 l join users u on u.id=l.uid left join brand9 b on b.uid=l.uid where l.id=? and kind in ('Order','Renewal')",i)
 if not r or not (g.admin or r['uid']==g.user['id']):abort(404)
 return render_template('receipt9.html',r=r)
@app.get('/monitor9/<int:j>')
def monitor9(j):
 a=scoped(j)
 if a['kind']!='Pterodactyl':abort(404)
 if request.args.get('console'):
  try:return redirect(remote9(a,'console'))
  except Exception:abort(503)
 try:
  last=one('select max(at) from sample9 where job=?',j)[0]
  if not last or last<now()-14:
   r=remote9(a)['attributes']['resources']
   q('insert or ignore into sample9 values(?,?,?,?,?)',j,now(),r['cpu_absolute'],r['memory_bytes'],r['disk_bytes'])
   q('delete from sample9 where job=? and at<?',j,now()-3600);db().commit()
  return jsonify([dict(x) for x in q('select * from sample9 where job=? order by at desc limit 40',j)][::-1])
 except Exception:abort(503)
@app.post('/ops9/<op>')
def ops9(op):
 uid=g.user['id'];f=request.form
 if demo:abort(403)
 page=f.get('page','Overview')
 if page not in PAGES9 and page!='Services':abort(400)
 def number(k):return int(f[k])
 def txt(k):
  v=f[k].strip()
  if not v or len(v)>1400:raise ValueError()
  return v
 def owner():
  if not g.admin:abort(403)
 try:
  fresh8()
  if op=='restore':
   owner();jid=number('id');a=scoped(jid)
   lease=one("select * from lease9 where job=? and state in ('Expired','Suspended')",jid)
   if not lease or not f.get('paid'):raise ValueError()
   move9(a['uid'],-a['price'],'Renewal','Manual renewal',f"restore:{jid}:{lease['due']}",jid)
   if lease['state']=='Suspended':
    try:remote9(a,'unsuspend')
    except Exception:raise ValueError()
   q("update lease9 set due=?,state='Active',renew=0,reminded=0 where job=?",now()+2592000,jid)
   note9(a['uid'],f'Service #{jid} restored')
  elif op in ('wallet','expense'):
   owner();target=number('uid')
   if not one('select 1 from users where id=?',target):abort(404)
   amount=decimal.Decimal(txt('amount'))*100
   if not amount.is_finite() or not 0<amount<=10**10 or amount!=int(amount):raise ValueError()
   kind='Expense' if op=='expense' else ('Credit' if f.get('direction')=='credit' else 'Debit')
   move9(target,int(amount)*(1 if kind=='Credit' else -1),kind,field('note'),'manual:'+field('ref'))
   note9(target,kind+' recorded · '+money(int(amount)))
  elif op=='ticket':
   tid=q("insert into ticket9(uid,title,state,created) values(?,?,'Open',?)",uid,field('title'),now()).lastrowid
   q('insert into reply9(ticket,uid,body,created) values(?,?,?,?)',tid,uid,txt('body'),now());note9(1,f'Ticket #{tid} opened')
  elif op=='reply':
   tid=number('id');t=one('select * from ticket9 where id=?',tid)
   if not t or not (t['uid']==uid or allowed9('support')):abort(403)
   if f.get('close'):q("update ticket9 set state='Closed' where id=?",tid)
   else:
    if t['state']!='Open':raise ValueError()
    q('insert into reply9(ticket,uid,body,created) values(?,?,?,?)',tid,uid,txt('body'),now())
   note9(t['uid'] if uid!=t['uid'] else 1,f'Ticket #{tid} updated')
  elif op=='announce':
   if not allowed9('announcements'):abort(403)
   note9(0,txt('body'))
  elif op=='read':q('insert or replace into read9 values(?,(select coalesce(max(id),0) from notice9))',uid)
  elif op=='revoke':q('delete from session9 where uid=? and sid=?',uid,field('sid'))
  elif op=='brand':
   color=field('color');logo=f['logo'].strip();domain=f['domain'].strip().lower()
   if not re.fullmatch('#[a-fA-F0-9]{6}',color) or (logo and not re.fullmatch(r'/static/[\w-]+\.(png|webp|jpg)',logo)) or (domain and not re.fullmatch('[a-z0-9.-]{3,150}',domain)):raise ValueError()
   if domain and cfg9().get('domains',{}).get(domain)!=uid:raise ValueError()
   q('insert or replace into brand9 values(?,?,?,?,?)',uid,field('name')[:32],logo,color,domain)
  elif op=='role':
   owner();target=number('uid')
   if owner8(target) or not one('select 1 from users where id=?',target):abort(403)
   if not confirm8(g.user):return redirect('/Team')
   q('insert or replace into role9 values(?,?,?)',target,field('name'),','.join(k for k in PERM9 if k in f))
  elif op=='rule':
   owner();pid=number('plan');mode=field('mode')
   if mode not in ('manual','pool','create') or (mode=='create' and str(pid) not in cfg9().get('templates',{})):raise ValueError()
   q('insert or replace into plan9 values(?,?)',pid,mode)
  elif op=='reserve':
   owner();aid=number('asset');pid=number('plan')
   if not one('select 1 from assets a join plans p on p.kind=a.kind where a.id=? and p.id=? and not exists(select 1 from jobs where asset=a.id)',aid,pid):raise ValueError()
   q('insert or replace into pool9 values(?,?)',aid,pid)
  elif op=='release':owner();q('delete from pool9 where asset=?',number('id'))
  elif op=='refund':
   owner();jid=number('id')
   j=one("select l.* from cash9 l join queue9 z on z.job=l.job where z.job=? and z.state in ('Sending','Check provider','Waiting') and l.kind='Order'",jid)
   if not j or not f.get('confirmed') or not one("select 1 from queue9 where job=? and (state!='Sending' or created<?)",jid,now()-600):raise ValueError()
   move9(j['uid'],-j['amount'],'Refund','Order reversed','refund:'+str(jid),jid)
   q('delete from queue9 where job=?',jid);q("update jobs set status='Cancelled' where id=?",jid)
  elif op=='renew':
   jid=number('id');a=scoped(jid)
   if a['uid']!=uid:abort(403)
   q("update lease9 set renew=1-renew where job=? and state='Active'",jid)
  elif op=='power':
   a=scoped(number('id'));signal=field('signal')
   if signal not in ('start','stop','restart') or a['kind']!='Pterodactyl' or one("select 1 from lease9 where job=? and state!='Active'",a['id']):abort(403)
   db().commit()
   try:remote9(a,'power',{'signal':signal})
   except Exception:flash('Provider unavailable. Check server status before retrying.');return redirect('/Services')
  else:abort(404)
  log('Workspace · '+op+' '+f.get('uid',f.get('id',''))[:20]);db().commit();flash('Saved')
 except (ValueError,KeyError,decimal.InvalidOperation,sqlite3.IntegrityError):
  db().rollback();flash('Check the inputs, provider configuration and available balance. No change was made.')
 return redirect('/'+page)
_running9=False
def run9():
 global _running9
 if _running9 or demo or app.testing:return
 _running9=True
 def tick():
  while True:
   try:
    with app.app_context(),open(path+'.worker9','a') as fd:
     fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
     worker9();time.sleep(55)
   except BlockingIOError:pass
   except Exception as e:app.logger.warning('Worker failed: %s',type(e).__name__)
   time.sleep(5)
 threading.Thread(target=tick,daemon=True).start()

pages={'Overview':'layout-dashboard','Services':'server','Requests':'list-checks','Customers':'users','Plans':'layers','Activity':'activity','Resellers':'user-round-cog','Connections':'unplug','Inventory':'boxes'}
@app.template_filter()
def stamp(t):return dt.datetime.fromtimestamp(t,dt.timezone.utc).strftime('%d %b, %H:%M') if t else 'Never'
@app.template_filter()
def money(v):return '₹'+format(v/100,',.2f').removesuffix('.00')
@app.route('/')
@app.route('/<page>')
def home(page='Overview'):
 nav=dict(list(pages.items())[:9 if g.admin else 6])
 nav.update({k:v for k,v in PAGES9.items() if g.admin or k not in ('Team','Automation')})
 if allowed9('inventory'):nav['Inventory']='boxes'
 nav['Settings']='settings-2'
 pref=one('select * from prefs where uid=?',g.user['id']) or dict(brand='',compact=False)
 detail=scoped(request.args.get('id')) if page=='Services' and 'id' in request.args else None
 tab=request.args.get('tab','overview')
 notes=q('select * from notes where job=? and uid=? order by rowid desc',detail['id'],g.user['id']).fetchall() if detail else []
 if page not in nav:abort(404)
 uid=g.user['id'];scope=0 if g.admin else uid
 jobs=q("""select j.*,c.name client,u.name owner,p.name planname,p.kind,a.name resource,a.seen,a.panel from jobs j join customers c on j.customer=c.id join users u on c.uid=u.id join plans p on j.plan=p.id left join assets a on j.asset=a.id where ?=0 or c.uid=? order by j.id desc""",scope,scope).fetchall()
 customers=q('select c.*,u.name owner from customers c join users u on c.uid=u.id where ?=0 or c.uid=? order by c.id desc',scope,scope).fetchall()
 plans=q('select * from plans where enabled or ?',g.admin).fetchall()
 users=q('select users.*, (id=1 or id in (select uid from owner8)) as isowner from users').fetchall() if g.admin else []
 assets=q('select a.*,j.label from assets a left join jobs j on a.id=j.asset order by a.name').fetchall() if allowed9('inventory') else []
 events=q('select e.*,u.name from events e join users u on u.id=e.uid where ?=0 or uid=? order by e.rowid desc limit 200',scope,scope).fetchall()
 panels=config() if g.admin else {}
 active=[j for j in jobs if j['status']=='Active'];pending=sum(j['status']=='Pending' for j in jobs)
 days=7 if request.args.get('days')=='7' else 30
 counts=[sum(j['created']//86400<=now()//86400-i for j in jobs) for i in reversed(range(days))]
 pts=[(i*600/(days-1),165-155*n/max(1,max(counts))) for i,n in enumerate(counts)]
 return render_template('main.html',**locals(),**context9(page),demo=demo,providers=providers,sync=dict(q('select * from panels')),kinds={k:sum(j['kind']==k for j in active) for k in providers},revenue=sum(j['price'] for j in active),date=lambda i:dt.datetime.fromtimestamp(now()-86400*i,dt.timezone.utc).strftime('%d %b'))
if __name__=='__main__':
 if demo:app.run(port=5055)
 elif sys.argv[1:] == ['init'] or sys.argv[1:2]==['add']:
  with app.app_context():
   init();first=not one('select 1 from users')
   if first!=(sys.argv[1]=='init'):sys.exit('Run init once, then add NAME QUOTA')
   name='Owner' if first else sys.argv[2];cap=10000 if first else int(sys.argv[3])
   pw=getpass.getpass('Password (14+ characters): ')
   if len(pw)<14 or pw!=getpass.getpass('Repeat: '):sys.exit('Password mismatch or too short')
   key=pyotp.random_base32();print('Private authenticator setup key for',name,key)
   if not pyotp.TOTP(key).verify(getpass.getpass('Current code: ')):sys.exit('Invalid code')
   newuser(name,pw,key,cap);db().commit();print('Created',name)
