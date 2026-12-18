# Network design and saved configuration

[Overview](../README.md) · [Physical connections](ports.md) · [Verification](verification.md)

The tables describe the working Packet Tracer save from 18 December 2026. The diagram uses consistent labels for readability. Device names such as Router5 and Switch1 WAN remain visible in the original project.

## Address plan

All routed networks use 255.255.255.0. WAN addresses in the table belong to 10.10.200.0/24.

| Router and configuration | Router ID | WAN interface | LAN interface | Branch pool |
|---|---|---|---|---|
| [JHB-RTR](../configs/JHB-RTR.ios) | 1.1.1.1 | Gi0/1 · .1 | Gi0/0 · 10.10.10.1 | 10.10.10.100–149 |
| [PTA-RTR](../configs/PTA-RTR.ios) | 2.2.2.2 | Gi0/1 · .2 | Gi0/0 · 10.10.20.1 | 10.10.20.100–149 |
| [CPT-RTR](../configs/CPT-RTR.ios) | 3.3.3.3 | Gi0/1 · .3 | Gi0/0 · 10.10.30.1 | 10.10.30.100–149 |
| [ISP-RTR](../configs/ISP-RTR.ios) | 4.4.4.4 | Gi0/0 · .4 | None | None |
| [AZURE-GW](../configs/AZURE-GW.ios) | 5.5.5.5 | Gi0/0 · .5 | Gi0/1 · 10.10.100.1 | Static servers |

OSPF process 1 advertises the WAN and attached LANs in area 0. Passive LAN interfaces advertise their prefixes without forming neighbours with end devices. The shared WAN is a single point of failure. A designated router coordinates OSPF information exchange on the segment. Its election does not determine the next hop for every packet.

## Services on 10.10.100.0/24

| Device | Address | Saved DNS A record or role |
|---|---|---|
| AZ-DNS | 10.10.100.10 | dns.mzansi.test |
| AZ-DHCP | 10.10.100.20 | dhcp.mzansu.test |
| AZ-WEB | 10.10.100.30 | www.mzansi.test |
| AZ-MAIL | 10.10.100.40 | mail.mzansi.test |
| AZ-FTP | 10.10.100.50 | ftp.mzansi.test |
| IT-ADMIN | 10.10.100.99 | Static management source |

The three branch Gi0/0 interfaces forward DHCP broadcasts to 10.10.100.20. The server selects a pool using the relay address and supplies the local gateway and DNS 10.10.100.10. Each pool has 50 addresses. Johannesburg uses PC0 and PC1, Pretoria PC6 and PC7, and Cape Town PC2 and PC3.

## Follow a request from Pretoria

1. PC6 asks 10.10.100.10 for www.mzansi.test. The A record returns 10.10.100.30.
2. The destination is outside the local /24. PC6 sends the frame to PTA-RTR at 10.10.20.1.
3. PTA-RTR forwards the packet across WAN-SW to 10.10.200.5. AZURE-GW forwards it out Gi0/1 through AZ-SW.
4. ACL 110 allows the HTTP request. A new connection from the same client to 10.10.100.50 on TCP 21 matches the first deny rule instead.

## Access policy

| Control | Placement | Effect and boundary |
|---|---|---|
| Extended ACL 110 | AZURE-GW Gi0/1 outbound | Denies Pretoria 10.10.20.0/24 to AZ-FTP TCP destination ports 21 and 20, then permits other IPv4 traffic. Port 21 blocks new FTP control sessions. Passive data ports are dynamic. |
| Standard ACL 10 | Inbound VTY 0–4 on all routers | Permits source 10.10.100.99 and denies other sources. SSH v2 uses local accounts and a five-minute idle timeout. This checks source IP. IT-ADMIN shares the server LAN. |
| FTP permissions | AZ-FTP lab account | Read, write and list enabled. Delete and rename absent from this account. A separate default account still has broader permissions. |

## Open findings

| Saved observation | Recommended follow-up |
|---|---|
| PC3 uses 10.10.30.10 statically with no IPv4 DNS server recorded. | Enable DHCP if all staff PCs should be dynamic. Verify the Cape Town lease and name resolution. |
| The DHCP A record uses mzansu.test. | Correct it to dhcp.mzansi.test and verify with nslookup. IP-based relay remains functional. |
| AZURE-GW uses mzanzi.test for its IOS domain. The others use mzansi.test. | Standardise the spelling in a working copy. Check SSH key naming and retest access. |
| The default serverPool remains alongside the three intended pools. FTP is enabled on all five servers. | Review the default pool, remove unused accounts and disable unneeded services. Retest the named FTP destination. |
| All branches depend on one WAN switch and a single server gateway. | A second routed path would allow a genuine failover test. The current recovery depends on restoring the link. |

The lab uses simulated FTP and POP3 with lab credentials. Keep those credentials isolated from personal and production accounts.
