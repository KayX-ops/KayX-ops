# Can Finance get a new DHCP lease after a link fails?

> **Change** · One link in the campus bundle went down. I forced Finance to request a fresh DHCP lease over the surviving link.  
> **Result** · The Linux client obtained 10.10.20.100 and reached both Sales and the DHCP server.

[Network engineering](../) / Campus switching · Walkthrough 01

**Walkthrough by Michael Kopano Matthews** · Pretoria, South Africa  
**Qualification** · Diploma in ICT (Applications Development), NQF 6, Sol Plaatje University  
**Specialisations** · Network engineering, network operations and software development  
**Professional development** · Cisco CCNA preparation in progress

## What happened when a link failed

The [Linux test](switching.sh) started with two active 802.3ad members carrying tagged VLANs 10 and 20. The Finance client received **10.10.20.100 from 10.10.60.10** through the relay. After one member went down the client discarded its address, completed a new DHCP exchange and reached both Sales and the DHCP server. The bundle returned to two members after restoration. [See the lease and member counts](observations.txt).

The client uses a no-op DHCP hook to protect the host. The harness checks the lease, then applies the expected address within the client namespace. The test covers link redundancy. It cannot establish Cisco Rapid PVST+ or HSRP behaviour.

The [separate VRRP test](gateway.sh) moved 10.10.20.1 from the priority-120 router to the priority-100 router and back. At each checkpoint one router owned the address, and two pings to the active router’s service loopback succeeded. [View the three checkpoints](gateway.txt). This measures ownership and reachability at each checkpoint, without timing convergence or testing DHCP during takeover.

## Cisco Packet Tracer exercise

A Finance PC can keep its old address through an outage. That makes a successful ping a weak test of DHCP relay. The useful evidence is a fresh lease while DIST1 is offline.

### Follow the failure

1. **Remove one cable first.** The two LACP members form one logical link. Losing Fa0/23 leaves Fa0/24. Check for one bundled member before drawing conclusions about STP or HSRP.
2. **Remove the gateway next.** After restoring the bundle, switch off DIST1. DIST2 has priority 100, below DIST1’s 120, but now it is the remaining candidate. The client should keep using the virtual address 10.10.20.1.
3. **Force a new lease.** Look for the relay address 10.10.20.3 in the forwarded Discover and a Finance offer from 10.10.60.10. A 10.10.10.x offer would point towards the wrong VLAN or pool.

[Four model cases](../decisions.txt) check priority selection under stated failure assumptions. The model does not negotiate LACP, elect a live gateway or measure convergence.

---

**Design and IOS configurations for a Packet Tracer build.** Device execution pending. The question is whether Finance can renew a lease when the preferred gateway goes offline.

~~~mermaid
flowchart TD
 D1[Distribution 1] <-->|Po1 • two LACP links| D2[Distribution 2]
 D1 --- A[Access switch]
 D2 --- A
 A --- S[Sales • VLAN 10]
 A --- F[Finance • VLAN 20]
 A --- H[DHCP • VLAN 60]
~~~

### Wiring and commissioning

Use two 3560 multilayer switches and a 2960 access switch in a blank simulation. Connect matching Fa0/23 and Fa0/24 between distribution switches. Connect Gi0/1 on each distribution switch to access Gi0/1 and Gi0/2 respectively. Attach Sales, Finance and Server-PT to access Fa0/1, Fa0/2 and Fa0/3.

Load [DIST1](dist1.cfg), [DIST2](dist2.cfg) and [ACCESS](access.cfg) from global configuration mode on the matching device. Check parser output before saving. Some simulated switch images lack HSRP on SVIs. Use an HSRP-capable image for that test. Save the access switch configuration and keep an untouched simulation copy. On fixed 802.1Q interfaces omit the encapsulation selection command.

Set the server to 10.10.60.10/24 with gateway 10.10.60.1. Enable DHCP and create these pools. Each uses 50 leases and mask 255.255.255.0.

| Pool | First lease | HSRP gateway | Relay sources |
|---|---|---|---|
| Sales | 10.10.10.100 | 10.10.10.1 | .2 and .3 in VLAN 10 |
| Finance | 10.10.20.100 | 10.10.20.1 | .2 and .3 in VLAN 20 |

### Change rehearsal

1. Set both PCs to DHCP. Check addresses and cross-VLAN pings. Inspect **show interfaces trunk**, **show spanning-tree vlan 20**, **show etherchannel summary** and **show standby brief**. Expect DIST1 as root and active gateway. Both members should be bundled. Verify one alternate access path.
2. Save a baseline. Shut only DIST1 Fa0/23. A single bundled link should remain. Confirm connectivity, then restore the port with **no shutdown** and wait for bundling.
3. Save both switch configurations before powering down DIST1. Record the last successful ping, missed replies and first recovery. Check DIST2 becomes active, then release and reacquire Finance’s lease from scratch. In Simulation mode inspect the DHCP Discover and the relay address. An ordinary renewal can unicast to the known server and skip the relay. Ping the server after the new ACK.
4. Restore DIST1, check preemption and compare the final STP tree with baseline. Record convergence from observed timestamps. The access switch and DHCP server remain single points of failure.
