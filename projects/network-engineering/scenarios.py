"""Small, explicit models of selected configuration decisions. No device emulation."""
from ipaddress import ip_address, ip_network
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def read(path):
    return (ROOT/path).read_text().splitlines()


def campus():
    # Account for parallel member loss separately from losing the whole gateway.
    candidates = {}
    for name in ('dist1', 'dist2'):
        lines = read(f'01-campus/{name}.cfg')
        priority = next(int(x.split()[-1]) for x in lines if 'standby 20 priority' in x)
        assert ' standby 20 ip 10.10.20.1' in lines
        assert ' ip helper-address 10.10.60.10' in lines
        assert ' channel-group 1 mode active' in lines
        candidates[name] = priority
    for case, unavailable, members, expect in [
        ('baseline', None, 2, 'dist1'), ('one bundle member lost', None, 1, 'dist1'),
        ('DIST1 powered off', 'dist1', 0, 'dist2'), ('preemption', None, 2, 'dist1')]:
        eligible = {k:v for k,v in candidates.items() if k != unavailable}
        active = max(eligible, key=eligible.get)
        assert active == expect
        print(f'Campus | {case} | Po1 members {members} | preferred gateway {active}')


def isp():
    lines = read('02-isp/edge.cfg')
    configured = []
    for line in lines:
        if line.startswith('ip route '):
            _, _, net, mask, via, ad = line.split()
            configured.append((ip_network(net+'/'+mask), int(ad), via))
    assert ' network 203.0.113.0 0.0.0.255 area 0' in read('02-isp/provider.cfg')
    nat = next(x.split()[-2] for x in lines if x.startswith('ip nat inside source'))
    for state, target, ospf, pat, expected in [
        ('normal', '203.0.113.10', True, nat, (24,110,True)),
        ('failure', '203.0.113.10', False, nat, (24,200,False)),
        ('after PAT change', '203.0.113.10', False, 'GigabitEthernet0/2', (24,200,True)),
        ('default lookup', '192.0.2.90', True, nat, (0,210,False))]:
        routes = configured.copy()
        if ospf:
            routes.append((ip_network('203.0.113.0/24'),110,'192.0.2.2'))
        net, ad, via = min((r for r in routes if ip_address(target) in r[0]),
                           key=lambda r:(-r[0].prefixlen, r[1]))
        out = 'GigabitEthernet0/1' if via == '192.0.2.2' else 'GigabitEthernet0/2'
        assert (net.prefixlen, ad, out == pat) == expected
        print(f'ISP | {state} | {net} AD {ad} via {via} | PAT interface matches: {pat == out}')


def decision(chain, src, dst, incoming, outgoing, port):
    # Interpret just the new IPv4 TCP flow subset used by the published test matrix.
    rules = '\n'.join(read('05-branch/policy.nft')).split('chain '+chain+' {')[1].split('}')[0]
    assert 'policy drop;' in rules
    for line in rules.splitlines():
        if not line.strip() or 'policy drop;' in line or 'ct state' in line:
            continue
        if 'udp ' in line or 'icmp ' in line:
            continue
        tests = re.findall(r'(iifname|oifname|ip saddr|ip daddr|tcp dport) "?([^ "]+)"?',line)
        fields = {'iifname':incoming, 'oifname':outgoing, 'ip saddr':src,
                  'ip daddr':dst, 'tcp dport':str(port)}
        if all((ip_address(fields[k]) in ip_network(v) if k.startswith('ip ')
                else fields[k]==v) for k,v in tests):
            return line.split()[-1]
    return 'drop'


def branch():
    admin, other, guest = '10.40.10.5','10.40.10.6','10.40.50.8'
    router, internal, public = '10.40.10.1','10.41.60.10','192.0.2.2'
    for case in [
        ('input',admin,router,'staff0','',22,'accept'),
        ('input',other,router,'staff0','',22,'drop'),
        ('forward',other,internal,'staff0','wg0',443,'accept'),
        ('forward',guest,public,'guest0','wan0',443,'accept'),
        ('input',guest,router,'guest0','',22,'drop'),
        ('forward',guest,internal,'guest0','wg0',443,'drop'),
        ('forward',guest,other,'guest0','staff0',22,'drop'),
        ('input',admin,router,'guest0','',22,'drop')]:
        result = decision(*case[:-1])
        assert result == case[-1], case
        print(f'Branch | {case[3]} {case[1]} -> {case[2]}:{case[5]} | {result}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    campus()
    isp()
    branch()
