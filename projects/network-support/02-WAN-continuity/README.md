# 02 / The backup route works in only one direction

> **Result** · The model showed traffic travelling both ways during a primary link outage.  
> **How I checked** · Head office lacked a route back to the branch. I added a backup route and checked both directions in Python.

**Ticket** · A branch has paid for a second circuit. During a primary-link outage the branch router selects its backup, yet HQ still appears unreachable. Check the reply path before replacing the cable.

```mermaid
flowchart LR
 B[Branch PC] ---|Gi0/2| R[BRANCH]
 R ---|Gi0/0 primary| H[HQ]
 R ---|Gi0/1 backup| H
 H ---|Gi0/2| P[HQ PC]
```

Follow the [setup steps](../README.md). Load [BRANCH](BRANCH.txt) and [HQ](HQ.txt). Connect matching router ports. Branch PC uses 10.2.1.10/24, gateway 10.2.1.1. HQ PC uses 10.2.2.10/24, gateway 10.2.2.1.

## Failure drill

1. Ping the other PC in both directions. Capture `show ip route` and `show running-config` on both routers. A floating route can be configured while absent from the active table.
2. On BRANCH enter `configure terminal`, `interface gi0/0`, `shutdown`, then `end`. Confirm the primary link is down at both ends. Check both routing tables and repeat the pings.
3. Restore Gi0/0 with `no shutdown` in interface mode. Apply [fix.txt](fix.txt) on **HQ**. It adds a return route for 10.2.1.0/24 via 10.2.0.5 at administrative distance 200. The primary static route keeps preference at distance 1.
4. Repeat the failure drill and restore the primary. Compare `tracert 10.2.2.10` from Branch PC with the active routes. Save a capture of each routing table.

| Model state | Branch next hop | HQ next hop |
| --- | --- | --- |
| Both links up | 10.2.0.2 | 10.2.0.1 |
| Primary down before fix | 10.2.0.6 | No route |
| Primary down after fix | 10.2.0.6 | 10.2.0.5 |
| Primary restored | 10.2.0.2 | 10.2.0.1 |

[Offline results](../checks.txt) also cover loss of the backup and loss of both circuits. In Packet Tracer require two-way replies on either surviving circuit. Restore the primary before applying [rollback](rollback.txt) on HQ.

**Handover** · Both circuits share routers. A failed router still isolates the branch. A fault farther upstream can also leave the local interface up and the preferred route installed.
