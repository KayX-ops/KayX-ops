# Three network support cases

**Michael Kopano Matthews · Pretoria · Cisco Packet Tracer build guides and offline tests**

Each folder contains a deliberately faulty starting configuration, a small change and a rollback. The diagrams and tickets are fictional. The [29 recorded checks](checks.txt) came from [a Python model](verify.py). Packet Tracer execution is still unverified. For actual Packet Tracer captures, see [Mzansi Metro Connect](../mzansi-metro-connect/docs/incidents.md).

| Ticket | First thing to compare | Change owner in the lab |
| --- | --- | --- |
| [01 · Finance has no gateway](01-Branch-activation/) | The VLAN lists at both ends of one trunk | CORE |
| [02 · Backup carries traffic only one way](02-WAN-continuity/) | Branch next hop against HQ return route | HQ |
| [03 · Guest can reach staff](03-Guest-isolation/) | First matching rule against intended policy | PROPERTY |

## Reproduce the checks

From this directory run `python verify.py` with Python 3.10 or later. No dependencies or network access required. A mismatch stops execution and names the failed expectation. As a negative test, change the backup next hop in a scratch copy of case 02's fix from .5 to .6. The return-path check should fail.

The model reads the included interface, trunk, route and ACL commands. It assumes the documented wiring, VLAN database, healthy endpoints and working links except for the stated WAN failure. It checks allowed VLAN intersections, directly reachable static next hops, administrative distance and ordered IPv4 rules. It does not emulate IOS, parse arbitrary configurations, measure packet loss or verify HTTP.

## Rebuild in Packet Tracer

1. Start a blank file for each case. Use Cisco 2911 routers, 2960-24TT switches, PC-PT clients and Server-PT where specified. Use straight-through cables between switches and routers or PCs, crossover for like devices and direct PC-to-router links. Use the port map in each case.
2. Decline the setup dialog. Paste each uppercase device file at the user EXEC prompt on the matching device. Check for rejected commands, configure the endpoints and wait for links to settle.
3. Save a baseline as `before.pkt`. Repeat the first ping after ARP resolves. Record the failing test and a working control. Apply only the named fix at the privileged EXEC prompt. Save `after.pkt` separately.
4. Capture both outcomes and the relevant show commands. Use a disposable copy to test rollback. It intentionally restores the original problem. Keep all changes inside this isolated lab.

[Back to Michael’s profile](https://github.com/KayX-ops)
