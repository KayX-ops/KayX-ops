"""Small, offline forwarding checks for the three supplied IOS examples.

Only the commands used by these examples are modelled. No device connections.
Run with Python 3.10+ from any directory.
"""
from pathlib import Path
from ipaddress import ip_address, ip_interface, ip_network

ROOT = Path(__file__).resolve().parent
results = []


def read(folder, name):
    return (folder / (name + '.txt')).read_text().splitlines()


def check(label, actual, expected):
    if actual != expected:
        raise AssertionError(f'{label}: {actual!r} != {expected!r}')
    results.append(f'PASS  {label} -> {actual}')


def ports(lines):
    interfaces = {}
    current = None
    for line in map(str.strip, lines):
        if line.startswith('interface '):
            current = interfaces.setdefault(line.split()[1], [])
        elif line in ('exit', 'end'):
            current = None
        elif current is not None:
            current.append(line)
    return interfaces


def address(cmds):
    ip, mask = next(x.split()[2:] for x in cmds if x.startswith('ip address '))
    return ip_interface(f'{ip}/{mask}')


def allowed(cmds):
    if 'switchport mode trunk' not in cmds:
        return set()
    values = set()
    for line in cmds:
        if line.startswith('switchport trunk allowed vlan '):
            group = set(line.split()[-1].split(','))
            if ' add ' in line:
                values |= group
            elif ' remove ' in line:
                values -= group
            else:
                values = group
    return values


def branch():
    folder = ROOT / '01-Branch-activation'
    access, edge = (ports(read(folder, n)) for n in ('ACCESS', 'EDGE'))
    core = read(folder, 'CORE')
    for state, change, expected in [('before', None, False), ('after', 'fix', True),
                                    ('rollback', 'rollback', False)]:
        if change:
            core += read(folder, change)
        mid = ports(core)
        trunks = [access['gi0/1'], mid['gi0/1'], mid['gi0/2']]
        common = set.intersection(*(allowed(p) for p in trunks))
        for idx, vlan in enumerate(['10', '20'], 1):
            pc = access[f'fa0/{idx}']
            gateway = edge[f'gi0/0.{vlan}']
            path = (f'switchport access vlan {vlan}' in pc and
                    'switchport mode access' in pc and vlan in common and
                    'no shutdown' in edge['gi0/0'] and
                    f'encapsulation dot1Q {vlan}' in gateway and
                    str(address(gateway)) == f'10.1.{vlan}.1/24')
            check(f'01 {state} VLAN {vlan} gateway path', path, vlan == '10' or expected)


def next_hop(lines, peer, destination, live):
    local_ports, far_ports = ports(lines), ports(peer)
    available = set()
    for port in live:
        local, far = local_ports[port], far_ports[port]
        if all('no shutdown' in p for p in (local, far)) and address(far).ip in address(local).network:
            available.add(address(far).ip)
    candidates = []
    for line in lines:
        if line.startswith('ip route '):
            _, _, subnet, mask, via, *distance = line.split()
            prefix = ip_network(f'{subnet}/{mask}')
            if ip_address(destination) in prefix and ip_address(via) in available:
                candidates.append((-prefix.prefixlen, int(distance[0]) if distance else 1, via))
    return min(candidates)[2] if candidates else 'no route'


def wan():
    folder = ROOT / '02-WAN-continuity'
    left, right = (read(folder, name) for name in ['BRANCH', 'HQ'])
    primary = ('10.2.0.2', '10.2.0.1')
    backup = ('10.2.0.6', '10.2.0.5')
    both = ['gi0/0', 'gi0/1']

    def test(label, live, expected):
        hops = (next_hop(left, right, '10.2.2.10', live),
                next_hop(right, left, '10.2.1.10', live))
        check('02 ' + label + ' (out, return)', hops, expected)

    test('baseline', both, primary)
    test('primary down before repair', both[1:], (backup[0], 'no route'))
    right += read(folder, 'fix')
    test('repaired, both up', both, primary)
    test('primary down after repair', both[1:], backup)
    test('backup down', both[:1], primary)
    test('both down', [], ('no route', 'no route'))
    test('primary restored', both, primary)
    for cmd in read(folder, 'rollback'):
        if cmd.startswith('no ip route '):
            right.remove(cmd[3:])
    test('rollback, primary down', both[1:], (backup[0], 'no route'))


def policy(lines, ingress, dst):
    bindings = [x.split()[2] for x in ports(lines)[ingress]
                if x.startswith('ip access-group ') and x.endswith(' in')]
    if not bindings:
        return 'permit'
    for line in lines:
        if line.startswith(f'access-list {bindings[-1]} '):
            _, _, action, protocol, source, *target = line.split()
            if (protocol, source) != ('ip', 'any'):
                raise ValueError(line)
            if target == ['any'] or ip_address(dst) in ip_network('/'.join(target)):
                return action
    return 'deny'


def guest():
    folder = ROOT / '03-Guest-isolation'
    router = read(folder, 'PROPERTY')
    for state, change, result in [('before', None, 'permit'), ('after', 'fix', 'deny'),
                                  ('rollback', 'rollback', 'permit')]:
        if change:
            router += read(folder, change)
        for host in (1, 10, 254):
            check(f'03 {state} guest to staff .{host}',
                  policy(router, 'gi0/0', f'10.3.20.{host}'), result)
        for port in ['gi0/0', 'gi0/1']:
            check(f'03 {state} {port} to portal', policy(router, port, '192.0.2.10'), 'permit')


if __name__ == '__main__':
    branch()
    wan()
    guest()
    print('Offline configuration model | No Cisco IOS or Packet Tracer execution')
    print(*results, sep='\n')
    print(f'{len(results)} checks passed')
