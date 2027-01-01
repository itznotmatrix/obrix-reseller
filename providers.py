import json,subprocess,urllib.request as u,urllib.parse as p
class Direct(u.HTTPRedirectHandler):
 def redirect_request(self,*args):return None
def read(base,path,auth):
 url=p.urlsplit(base)
 if url.scheme!='https' or not url.hostname or url.username or url.query or url.fragment or url.path.strip('/'):raise ValueError()
 req=u.Request(base.rstrip('/')+path,headers={'Authorization':auth,'Accept':'application/json'})
 with u.build_opener(u.ProxyHandler({}),Direct()).open(req,timeout=10) as r:return json.loads(r.read(8000000))
def inventory(c):
 k=c['kind'];host=c['url'];token=c['token']
 out={}
 def add(key,name):
  if not key or not name or str(key) in out:raise ValueError()
  out[str(key)]=str(name)[:180]
 if k=='Pterodactyl':
  for n in range(1,101):
   r=read(host,'/api/application/servers?per_page=100&page='+str(n),'Bearer '+token)
   for obj in r['data']:
    a=obj['attributes'];add(a['uuid'],a['name'])
   if n>=int(r['meta']['pagination']['total_pages']):break
  else:raise ValueError()
 elif k=='cPanel':
  r=read(host,'/json-api/listaccts?api.version=1','whm '+c['user']+':'+token)
  if str(r['metadata']['result'])!='1':raise ValueError()
  for a in r['data']['acct']:add(a['user'],a['domain'])
 elif k=='Proxmox':
  for a in read(host,'/api2/json/cluster/resources?type=vm','PVEAPIToken='+c['user']+'='+token)['data']:
   if not a.get('template'):add(a['id'],a.get('name') or a['id'])
 elif k=='Virtualizor':
  r=subprocess.run(['php','virtual.php'],input=json.dumps(c),capture_output=True,text=True,timeout=30,check=True)
  for a in json.loads(r.stdout):add(a['vpsid'],a['hostname'])
 else:raise ValueError()
 return out
