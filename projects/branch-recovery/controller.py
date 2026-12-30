"""Supervise one lab instance only. Never issue host routing commands."""
import argparse
import json
import os
import re
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

IP = '203.0.113.10'
GATEWAY = dict(primary='192.0.2.2', backup='198.51.100.2')

def ns(node,*args):
    lab = os.environ['LAB']
    if not re.fullmatch('pta-[0-9]+', lab):
        raise RuntimeError('invalid namespace prefix')
    return subprocess.check_output(['ip','netns','exec',lab+'-'+node,*args], text=True, timeout=5).strip()

def probe():
    return json.loads(ns('till','python3','probe.py'))

def route(path):
    ns('edge','ip','route','replace','table','110',IP+'/32','via',GATEWAY[path],'dev',path,'onlink')

def require(test, message):
    if not test:
        raise RuntimeError(message)

class Controller:
    def __init__(self, emit, sample=probe, change=route):
        self.emit, self.sample, self.change = emit, sample, change
        self.active = 'primary'
        self.bad = self.good = self.eligible = self.restored = 0
        self.opened = None
        self.count = 0
        self.cooldown = 0

    def tick(self):
        self.cooldown = max(0, self.cooldown - 1)
        data = self.sample()
        self.emit('sample', active=self.active, probes=data)
        client = data['customer']
        ok = client['path'] == self.active
        alt = 'backup' if self.active == 'primary' else 'primary'
        self.good = self.good+1 if data['primary']['path']=='primary' else 0
        self.bad = 0 if ok else self.bad+1
        self.restored = self.restored+1 if ok else 0
        self.eligible = self.eligible+1 if data[alt]['path']==alt else 0
        if self.bad == 2:
            if self.opened is None:
                self.opened = time.monotonic()
                self.count += 1
                self.emit('incident', number=self.count, layer=client['stage'], active=self.active)
            if self.eligible < 2 or data[self.active]['path'] == self.active:
                self.emit('escalate', reason='No confirmed path improvement')
        if self.opened is not None and self.restored >= 2:
            self.emit('resolved', seconds=round(time.monotonic()-self.opened,3))
            self.opened = None
        fail = self.bad>=2 and self.eligible>=2 and data[self.active]['path']!=self.active
        back = ok and self.active=='backup' and self.good>=5 and self.opened is None
        if (fail or back) and not self.cooldown:
            self.change(alt)
            after = self.sample()['customer']
            self.emit('attempt',target=alt, customer=after)
            self.eligible = self.good = 0
            if after['path'] != alt:
                self.change(self.active)
                self.emit('rollback', restored_route=self.active)
                self.cooldown = 10
                self.emit('escalate', reason='Customer verification failed. Retrying after ten samples.')
                return
            self.active = alt
            self.bad = self.restored = 0
            self.emit('failover' if fail else 'failback', active=alt)
        return data

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--watch',action='store_true',help='stay up until interrupted')
    args = parser.parse_args()
    out = Path(os.environ['OUT'])
    start = time.monotonic()
    records = []
    def emit(event, **info):
        row = dict(event=event,t=round(time.monotonic()-start,3),
                   utc=datetime.now(timezone.utc).isoformat(),**info)
        if not args.watch:
            records.append(row)
        with (out/'events.jsonl').open('a') as file:
            print(json.dumps(row),file=file)
        if event!='sample':
            print(json.dumps(row))
    c = Controller(emit)
    def ticks(n):
        for _ in range(n):
            time.sleep(.35)
            data = c.tick()
        return data
    baseline = ticks(2)
    for key, expected in [('customer','primary'),('primary','primary'),('backup','backup')]:
        require(baseline[key]['path']==expected, str(baseline))
    emit('baseline', probes=baseline)
    if args.watch:
        print('Watching. Ctrl+C tears down the lab.')
        while True:
            time.sleep(1)
            c.tick()
    def fault(kind):
        ns('provider','nft','flush','chain','ip','faults','input')
        if kind in ('http','dns','shared'):
            rule = [] if kind=='shared' else ['iifname','uplink']
            rule += ['udp','dport','53'] if kind=='dns' else ['tcp','dport','8080']
            ns('provider','nft','add','rule','ip','faults','input',*rule,'drop')
        emit('fault', kind=kind)
    summary = []
    for issue in ('http','dns','shared','pat','link'):
        if issue=='link':
            ns('edge','ip','link','set','primary','down')
        if issue=='pat':
            # Only new primary sessions skip SNAT. Keep the backup translation intact.
            ns('edge','nft','insert','rule','ip','branch','post','oifname','primary','return')
        fault(issue)
        mark = len(records)-1
        if issue in ('http','pat'):
            emit('router_ping',output=ns('edge','ping','-c1','-W1',IP))
        first = ticks(1)
        require(c.active=='primary' and first['customer']['path'] is None,'premature switch or missing outage')
        require(first['customer']['stage']==('dns' if issue in ('dns','link','pat') else 'http'),str(first))
        second = ticks(1)
        require(c.opened is not None,'incident not detected')
        if issue=='shared':
            require(c.active=='primary' and second['backup']['stage']=='http','unhealthy backup used')
            require(any(r['event']=='escalate' for r in records[mark:]),'no escalation')
            fault('clear')
            ticks(2)
        else:
            require(c.active=='backup','backup not selected')
            require(ticks(2)['customer']['path']=='backup','customer not restored')
            require(c.opened is None,'incident not closed')
            if issue=='link':
                ns('edge','ip','link','set','primary','up')
                ns('edge','ip','route','replace','table','111',IP+'/32','via',GATEWAY['primary'],'dev','primary','onlink')
            if issue=='pat':
                table = ns('edge','nft','-a','list','chain','ip','branch','post')
                handle = next(line.split('# handle ')[1].strip() for line in table.splitlines() if 'return' in line)
                ns('edge','nft','delete','rule','ip','branch','post','handle',handle)
            fault('clear')
            ticks(4)
            require(c.active=='backup','early failback')
            for _ in range(10):
                ticks(1)
                if c.active=='primary':
                    break
        require(c.active=='primary' and c.opened is None,'failed recovery')
        require(ticks(1)['customer']['path']=='primary','failed final client check')
        events = records[mark:]
        def at(event):
            return next(r['t'] for r in events if r['event']==event)
        summary.append(dict(fault=issue, detect_s=round(at('incident')-at('fault'),3),
                            verified_s=round(at('resolved')-at('fault'),3),
                            switches=sum(r['event']=='failover' for r in events)))
        print('PASS',summary[-1])
    require(c.count==5, 'incident count')
    for _ in range(30):
        if 'via 192.0.2.2' in ns('edge','ip','route','get',IP):
            break
        time.sleep(.5)
    require('via 192.0.2.2' in ns('edge','ip','route','get',IP),'OSPF route did not return')
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    emit('complete',incidents=c.count)

if __name__ == '__main__':
    main()
