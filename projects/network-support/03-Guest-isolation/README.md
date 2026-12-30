# 03 / The guest network reaches a staff workstation

> **Result** · The model blocked guest access to three staff addresses and kept the portal available.  
> **How I checked** · A rule allowed all traffic too early. I put the staff restriction first and tested guest and staff access in Python.

**Ticket** · A guest can ping a staff PC even though the router has a deny rule. The reception team needs the portal to stay available to both groups.

```mermaid
flowchart LR
 G[Guest] -->|Gi0/0 inbound ACL| R[PROPERTY]
 R ---|Gi0/1| S[Staff]
 R ---|Gi0/2| P[Portal]
```

Use the [setup steps](../README.md) and [PROPERTY](PROPERTY.txt). Connect endpoints directly to the indicated router ports. Use /24 masks and the .1 gateway in each subnet. Enable HTTP on Server-PT.

| Endpoint | Address | Test |
| --- | --- | --- |
| Guest | 10.3.10.10 | Ping 10.3.20.10 and browse to http://192.0.2.10 |
| Staff | 10.3.20.10 | Browse to http://192.0.2.10 |
| Portal | 192.0.2.10 | Serve the default landing page |

## Finding and change

Check `show ip interface gi0/0` for the inbound binding. Read `show access-lists` from the top. ACL 110 permits every IP packet before the staff deny can match. The presence of a deny line alone proves very little.

Apply [fix.txt](fix.txt) on **PROPERTY**. It builds ACL 111 before moving the interface binding, leaving 110 intact for [lab rollback](rollback.txt). The first rule blocks traffic entering from the guest interface to 10.3.20.0/24. The remaining permit keeps the portal reachable.

**Acceptance** · Confirm guest-to-staff ping fails while both browsers can still load the portal. Inspect ACL counters where available. A dead staff PC could create a false pass, so verify its gateway separately. If either portal check fails, inspect the binding and test rollback only in the isolated copy.

[Model output](../checks.txt) covers three staff destinations and both portal paths. It checks IPv4 policy decisions only. The filter is stateless and also blocks guest replies to staff-initiated connections. The broad permit would need review before adding another internal subnet.
