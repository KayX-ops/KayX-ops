# Which interface did the administrator arrive on?

> **Change** · Guests needed the public portal without access to staff services. I restricted guest traffic with nftables.  
> **Result** · Linux tests blocked guest HTTPS to the internal server and SSH to the router. Staff HTTPS and the public portal still worked.

[Network engineering](../) / Branch security · Walkthrough 05

**Walkthrough by Michael Kopano Matthews** · Pretoria, South Africa  
**Qualification** · Diploma in ICT (Applications Development), NQF 6, Sol Plaatje University  
**Specialisations** · Network engineering, network operations and software development  
**Professional development** · Cisco CCNA preparation in progress

## Measured results · five isolated Linux systems

[Run the lab](branch.sh) · [Inspect the recorded packet counters](observations.txt)

Two WireGuard routers exchanged a handshake and both tunnel pings returned. The staff client reached internal HTTPS and the guest client reached the permitted public test portal. Guest connections to internal HTTPS and router SSH timed out. The input and guest forwarding deny counters each recorded three packets.

A temporary SSH key could run only the firewall export command. The test saved the Pretoria rules through SSH, removed that lab table, restored it from the backup and checked staff HTTPS again. The backup is ephemeral. This tests firewall recovery, not a full router image restore. Both namespaces and all keys are removed on exit.

## Design and manual checks

The planned administrator address is 10.40.10.5. It belongs on staff0. The same source address arriving through guest0 must never grant management access.

### Follow the policy decision

1. **Choose the chain.** An SSH connection to the router itself enters input. A guest trying to reach a staff workstation enters forward. Testing one leaves the other unexamined.
2. **Check the exception before the deny.** A guest can reach 192.0.2.2 on TCP 443 via wan0. The following guest rule drops other forwarded traffic. The internal server 10.41.60.10 is available to staff through wg0.
3. **Keep a positive control.** Verify the staff HTTPS request succeeds before interpreting a guest failure. If both fail, check the tunnel, return route and application listener first.

[Eight policy decisions](../decisions.txt) cover new IPv4 TCP flows, including the same admin address on two interfaces. The narrow Python model skips connection tracking and does not load either firewall.

---

**Linux virtual routers, WireGuard and nftables.** The optional VM procedure below uses separate operator accounts. The automated test uses a forced-command key on an isolated router. Can a guest reach the public portal without gaining access to the internal one?

~~~mermaid
flowchart LR
 S[Staff] --- A[Pretoria]
 G[Guests] --- A
 A <-->|WireGuard over private WAN| B[Johannesburg]
 B --- H[Internal HTTPS]
~~~

Use disposable Linux VMs with console access, snapshots and isolated virtual switches. Never load this default-drop [ACL](policy.nft) over a remote production session. Use static IPv4 addresses and enable IPv4 forwarding on both lab routers.

| Router | Interfaces | WireGuard peer settings |
|---|---|---|
| Pretoria | staff0 10.40.10.1/24, guest0 10.40.50.1/24, wan0 192.0.2.1/30, wg0 10.200.0.1/30 | Endpoint 192.0.2.2:51820, AllowedIPs 10.200.0.2/32, 10.41.60.0/24 |
| Johannesburg | lan0 10.41.60.1/24, wan0 192.0.2.2/30, wg0 10.200.0.2/30 | Endpoint 192.0.2.1:51820, AllowedIPs 10.200.0.1/32, 10.40.10.0/24 |

Create a local wg-quick file on each router using the table and this pattern. Generate independent keys locally with wg genkey under umask 077. Exchange public keys only. Keep the private files mode 600.

~~~ini
[Interface]
Address = <local wg0 CIDR>
ListenPort = 51820
PrivateKey = <local private key>

[Peer]
PublicKey = <other router public key>
Endpoint = <peer WAN endpoint>
AllowedIPs = <peer prefixes from table>
~~~

1. Check the [Johannesburg rules](johannesburg.nft) with **nft -c -f johannesburg.nft** and apply from its isolated console with **nft -f johannesburg.nft**. On Johannesburg allow peer UDP 51820, stateful replies, guest HTTPS to the WAN test portal and staff HTTPS from wg0 to 10.41.60.10. Add a return route for 10.40.50.0/24 via 192.0.2.1 on wan0. Host the simulated public portal on 192.0.2.2 and the internal portal on 10.41.60.10. Use the local .1 gateways for clients and server.
2. Run wg-quick up wg0 on each. On Pretoria, provision key-only SSH for a lab operator, disable root login and verify from 10.40.10.5. Keep console access open.
3. Back up the baseline with nft list ruleset > before.nft and store a protected offline copy of local configs. On a clean Pretoria VM, check nft -c -f policy.nft before applying nft -f policy.nft. Confirm wg show reports a handshake after traffic.
4. Run the matrix below. Compare nft list table inet branch_lab counters before and after each new connection. A service must work from its authorised source before a failed test demonstrates isolation.

| Source | Destination | Expect |
|---|---|---|
| Staff 10.40.10.5 | 10.40.10.1 TCP 22 | Allow with key |
| Staff 10.40.10.6 | 10.40.10.1 TCP 22 | Drop |
| Staff 10.40.10.6 | 10.41.60.10 TCP 443 | Allow over wg0 |
| Guest 10.40.50.8 | 192.0.2.2 TCP 443 | Allow via WAN |
| Guest 10.40.50.8 | Router SSH, staff SSH or internal HTTPS | Drop |

Rollback from console with nft delete table inet branch_lab if the table was new. Remove the corresponding new Johannesburg table with **nft delete table inet jhb_lab** from that console. Compare the remaining ruleset against before.nft and restore snapshots. Publish only redacted counters and the test matrix.
