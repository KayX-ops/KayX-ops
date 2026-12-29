"""Offline checks. Run without -O. No network or elevated permissions needed."""
import csv
import struct
import sys
from pathlib import Path

if not __debug__:
    raise RuntimeError("Run without -O to enable checks")
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / '03-noc'))
import watch

r = watch.replay()
assert (r['up'],r['mttr'],r['state']) == (72.7,90,'UP')
assert r['samples'][2]['load'] == 88
assert [a[0] for a in r['alerts'] if a[1]=='DOWN'] == [180,480]
partial = watch.analyse([[0,1,1,'1',20,100,''],[1,1,0,'',0,100,'']])
assert partial['mttr'] is None and partial['samples'][1]['load'] is None
with (root/'03-noc/measured.csv').open() as f:
    runs = list(csv.DictReader(f))
assert [i for i,row in enumerate(runs) if row['received']=='0'] == [3,4]
assert int(runs[5]['elapsed_ms'])-int(runs[3]['elapsed_ms']) == 2002
with (root/'03-noc/repeat.csv').open() as f:
    repeat = list(csv.DictReader(f))
assert [row['received'] for row in repeat] == [row['received'] for row in runs]
assert int(repeat[5]['elapsed_ms']) - int(repeat[3]['elapsed_ms']) == 2046
print("NOC replay, counter reset and recorded interruption OK")


def valid(data):
    data += bytes(len(data)%2)
    total = sum(int.from_bytes(data[i:i+2],'big') for i in range(0,len(data),2))
    return total % 65535 == 0


frames = []
with (root/'04-packets/pretoria.pcap').open('rb') as f:
    assert struct.unpack('<IHHIIII', f.read(24)) == (0xa1b2c3d4,2,4,0,0,65535,1)
    while header := f.read(16):
        _,_,count,original = struct.unpack('<IIII',header)
        frame = f.read(count)
        assert len(frame) == original == count
        frames.append(frame)
        if frame[12:14] == bytes.fromhex('0806'):
            continue
        ip = frame[14:14+int.from_bytes(frame[16:18],'big')]
        assert valid(ip[:20])
        if ip[9] == 6:
            assert valid(ip[12:20]+struct.pack('!HH',6,len(ip)-20)+ip[20:])
        if ip[9] == 1:
            assert valid(ip[20:])
assert len(frames)==19
assert [x[284] for x in frames[:4]]==[1,2,3,5]
assert [x[21] for x in frames[4:6]]==[1,2]
assert [x[41] for x in frames[6:11] if x[34]==0]==[1,3]
assert frames[12][45]&15==3
assert [x[47] for x in frames[13:16]]==[2,18,16]
assert frames[16][34:]==frames[17][34:]
print("19 frames, checksums and protocol sequence OK")

for i in (1,2):
    cfg=(root/f'01-campus/dist{i}.cfg').read_text()
    assert cfg.count('ip helper-address 10.10.60.10')==2
    assert 'channel-group 1 mode active' in cfg
    for v in (10,20,60):
        assert f'standby {v} ip 10.10.{v}.1' in cfg
for name in ('access','dist1','dist2'):
    assert 'allowed vlan 10,20,60' in (root/f'01-campus/{name}.cfg').read_text()
edge=(root/'02-isp/edge.cfg').read_text()
assert '198.51.100.2 200' in edge and 'GigabitEthernet0/1 overload' in edge
assert '198.51.100.2 255.255.255.252' in (root/'02-isp/provider.cfg').read_text()
rules=(root/'05-branch/policy.nft').read_text()
assert rules.count('policy drop;')==2
assert rules.index('192.0.2.2 tcp dport 443')<rules.index('"guest0" counter drop')
print("Campus, ISP and branch configuration text checks OK")

# Prove the published fixtures still match current code.
import subprocess
import json
import tempfile
import shutil

def run(path):
    return subprocess.check_output([sys.executable, str(root/path)], text=True)

assert run('scenarios.py') == (root/'decisions.txt').read_text()
assert run('03-noc/events.py') == (root/'03-noc/event-log.txt').read_text()
assert json.loads(run('04-packets/dns_trial.py')) == json.loads((root/'04-packets/dns-results.json').read_text())
with tempfile.TemporaryDirectory() as tmp:
    for folder, script, target in [('04-packets','generate.py','pretoria.pcap'),
                                    ('03-noc','build.py','dashboard.html')]:
        copy = Path(tmp)/folder
        shutil.copytree(root/folder, copy)
        (copy/target).unlink()
        subprocess.run([sys.executable, str(copy/script)], check=True)
        if target.endswith('.html'):
            assert (copy/target).read_text(encoding='utf8') == (root/folder/target).read_text(encoding='utf8')
        else:
            assert (copy/target).read_bytes() == (root/folder/target).read_bytes()
print('16 model cases, UDP event replay, DNS records, PCAP and dashboard rebuilds OK')
