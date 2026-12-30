# 01 / Sales is online. Finance cannot reach its gateway.

> **Result** · Finance and Sales could both reach their gateways in the model.  
> **How I checked** · The switch link excluded Finance. I added its network, VLAN 20, and verified in Python that undoing the change isolated Finance again.

**Ticket** · At a new branch two desks share one switch. Sales can reach its gateway. The Finance user has a static IP, so renewing DHCP won't help. Keep Sales connected throughout the change.

```mermaid
flowchart LR
 S[Sales] -->|Fa0/1| A[ACCESS]
 F[Finance] -->|Fa0/2| A
 A -->|Gi0/1 to Gi0/1| C[CORE]
 C -->|Gi0/2 to Gi0/0| E[EDGE]
```

Start with the [setup steps](../README.md) and load [ACCESS](ACCESS.txt), [CORE](CORE.txt) and [EDGE](EDGE.txt). Sales uses 10.1.10.11/24 and gateway 10.1.10.1. Finance uses 10.1.20.11/24 and gateway 10.1.20.1.

## Finding

On ACCESS, `show vlan brief` should place Fa0/2 in VLAN 20. That proves the desk is in the right broadcast domain locally. Follow the tag with `show interfaces trunk` on each switch. ACCESS allows 10 and 20, but the facing CORE Gi0/1 allows only 10. The second trunk already carries both. EDGE has both router subinterfaces.

## Change and acceptance

Apply [fix.txt](fix.txt) on **CORE**. The word `add` matters. Replacing the allowed list with 20 alone would move the outage to Sales.

| Probe | Initial expectation | After change |
| --- | --- | --- |
| Sales to 10.1.10.1 | Reply | Reply |
| Finance to 10.1.20.1 | Timeout | Reply |
| Finance to 10.1.10.11 | Timeout | Reply |

Check that VLAN 20 appears in the forwarding list on both sides. If Sales loses access, restore the saved baseline. [Rollback](rollback.txt) removes only the added VLAN. The [offline checks](../checks.txt) cover both gateway paths across all three states. Inter-VLAN ping remains a simulator check.

**Handover** · Keep both desks on the acceptance checklist. A successful Finance ping alone would miss a regression on Sales.
