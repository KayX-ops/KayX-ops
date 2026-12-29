"""Commission only the disposable Zabbix instance created by run.sh."""
import os
import json
import time
from urllib.request import Request, urlopen

url = 'http://127.0.0.1:' + str(int(os.environ['LAB_PORT'])) + '/api_jsonrpc.php'
token = None


def call(method, params):
    payload = {'jsonrpc':'2.0', 'id':1, 'method':method, 'params':params}
    headers = {'Content-Type':'application/json-rpc'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    req = Request(url, json.dumps(payload).encode(), headers)
    with urlopen(req,timeout=6) as f:
        reply = json.load(f)
    if 'error' in reply:
        raise ValueError(reply['error']['data'])
    return reply['result']


for _ in range(55):
    try:
        version = call('apiinfo.version', {})
        if version.startswith('7.0.'):
            break
    except (OSError,ValueError):
        pass
    time.sleep(3)
else:
    raise RuntimeError('Zabbix web or database did not start')
print('Zabbix',version,flush=True)
# Initial bootstrap login on a newly created, isolated database.
token = call('user.login', {'username':'Admin','password':'zabbix'})
group = call('hostgroup.create', {'name':'Mzansi virtual network'})['groupids'][0]
name = 'PTA-LOOP'
host = call('host.create', {'host':name,'groups':[{'groupid':group}],
    'interfaces':[{'type':2,'main':1,'useip':1,'ip':os.environ['LAB_IP'],'dns':'','port':'161',
      'details':{'version':2,'community':os.environ['LAB_READ'],'bulk':0}}]})['hostids'][0]
interface = call('hostinterface.get',{'hostids':[host]})[0]['interfaceid']
items = {}
for key, oid in [('uptime','.1.3.6.1.2.1.1.3.0'),('inbytes','.1.3.6.1.2.1.31.1.1.1.6.1')]:
    items[key] = call('item.create', {'hostid':host,'interfaceid':interface,
        'name':'Lab '+key,'key_':'pta.'+key,'type':20,'value_type':3,
        'snmp_oid':oid,'delay':'5s'})['itemids'][0]
call('trigger.create',{'description':'Pretoria SNMP samples missing for one minute',
                       'expression':'nodata(/PTA-LOOP/pta.uptime,60s)=1','priority':4})
for _ in range(50):
    time.sleep(3)
    rows = call('item.get',{'itemids':list(items.values()),
                'output':['key_','lastclock','lastvalue','prevvalue','error']})
    if len(rows)==2 and all(int(x['lastclock'])>0 for x in rows) and any(
        x['key_']=='pta.uptime' and float(x['lastvalue'])>float(x['prevvalue'] or 0)>0 for x in rows):
        for row in rows:
            print('PASS Zabbix SNMP', row['key_'],row['lastclock'],row['lastvalue'])
        break
else:
    raise RuntimeError('Missing SNMP data: '+str([r['error'] for r in rows]))
call('user.logout', [])
