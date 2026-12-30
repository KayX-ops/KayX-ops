# Mzansi Metro Connect

> **Result** · The Cape Town user downloaded the full 341-byte file.  
> **How I checked** · The server name pointed to the mail server. I corrected the address and confirmed the new lookup and download in Packet Tracer.

**Michael Kopano Matthews** · Cisco Packet Tracer 9.0.1 · Johannesburg, Pretoria and Cape Town

I built a three-office network to answer a practical question. Can one team manage a shared set of services while giving each office different access rights? I configured OSPF, centralised DHCP and DNS, deployed an intranet, mail and file sharing, then tested what users could still reach during outages.

The most revealing fault was an FTP login failure. A server answered the connection, but it rejected a valid username. Checking the DNS answer showed that the client had reached the mail server. [Read the investigation](docs/incidents.md#ftp-login-failure).

![Five servers and the administration workstation connect through AZURE-GW to a shared WAN serving three offices and an ISP peer.](assets/topology.png)

[Four-page case study](assets/Mzansi_Metro_Case_Study.pdf) · [Full-size topology PDF](assets/topology.pdf) · [Network design](docs/design.md) · [Switch ports](docs/ports.md) · [Test evidence](docs/verification.md) · [Incident reports](docs/incidents.md)

## What the lab demonstrates

| Question | Evidence |
|---|---|
| How does Cape Town reach the other offices after a link failure? | [OSPF neighbours and three recovered routes](evidence/ospf-recovery.png) |
| Can the network block one site's FTP traffic while forwarding other traffic? | [ACL 110 counters and outbound interface](evidence/ftp-acl.png) |
| Can an administrator manage a router from another workstation? | [Remote session](evidence/ssh-login.webp) and [subsequent PC0 refusal](evidence/ssh-refused.webp) |
| What changes when DHCP goes offline? | [PC7 fails to renew](evidence/dhcp-failed.png) while [an existing client stays connected](evidence/dhcp-existing.png) |
| How do I tell a DNS outage from a routing failure? | [DNS timeout](evidence/dns-timeout.png) with [direct IP reachability](evidence/dns-ip-test.png) |

## Design in brief

The simulation uses five Cisco 2911 routers, five 2960 switches, five servers and seven workstations. Each branch has its own /24 LAN. A shared Ethernet segment joins all five routers in OSPF area 0. The ISP router participates as a peer. Branch traffic can reach the server gateway directly across the WAN.

“Azure” names the simulated data centre in Packet Tracer. All services run on Server-PT devices. There is no Azure subscription, public internet path or redundant WAN in this design.

## Review the implementation

The [router excerpts](configs/) preserve the saved routing, relay, ACL and VTY settings. Credentials, keys, command history and the binary lab file are excluded. The excerpts support code review and omit setup steps needed to rebuild the lab. [Rebuild and test notes](docs/verification.md) describe the sequence and what remains to verify.

The snapshot records five DHCP workstations and one static branch PC. It also contains two spelling inconsistencies. [Open findings](docs/design.md#open-findings) records the exact values and proposed checks.
