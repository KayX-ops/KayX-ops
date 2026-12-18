# Build sequence and verification

[Overview](../README.md) · [Address plan](design.md) · [Port map](ports.md) · [Incidents](incidents.md)

## Recreate the lab

1. In Packet Tracer, place five 2911 routers, five 2960-24TT switches, five Server-PT devices and seven PCs. Cable the [21 links](ports.md) using copper straight-through connections.
2. Assign the routed interfaces from the [address plan](design.md). Enable each connected interface with `no shutdown`. Configure OSPF process 1 and passive interfaces using the [router excerpts](../configs/). Check the WAN neighbours and the remote LAN routes before configuring services.
3. Give the servers static /24 addresses, gateway 10.10.100.1 and DNS 10.10.100.10. Configure the A records, correcting the DHCP hostname listed in the findings. Set three DHCP pools with 50 leases each and configure the three branch relays. Check one new lease per office.
4. Enable HTTP on AZ-WEB. Create a landing page as index.html. Enable SMTP and POP3 on AZ-MAIL for mzansi.test. Set up jhb, pta and cpt on PC0, PC6 and PC2 with mail.mzansi.test for both servers. Use fresh lab passwords. Enable FTP on AZ-FTP with read, write and list permissions.
5. Verify FTP from each site before applying ACL 110. Then test an allowed and a denied connection. Check counters on AZURE-GW.
6. Assign IT-ADMIN 10.10.100.99/24 and gateway 10.10.100.1. Configure unique lab secrets, hostnames and the domain, generate 2048-bit RSA keys, then configure SSH v2 and local VTY login. Test all routers before adding ACL 10. Keep console access open. Check a fresh login from IT-ADMIN and a refusal from a staff PC on every router before saving.
7. Save a baseline. Run each fault separately in a copy, restore the service or cable and repeat the original test. Record observations before saving changes.

## Evidence matrix

“Captured” has a linked screenshot. “Configured” comes from the saved file. “Reported” describes a manual test without a retained capture in this pack.

| Check | Observation | Evidence |
|---|---|---|
| OSPF | Three remote prefixes recovered on CPT-RTR | [Captured](../evidence/ospf-recovery.png) |
| DNS | Timed out during outage, then resolved the web server | [Failure](../evidence/dns-timeout.png) · [Recovery](../evidence/dns-restored.png) |
| DHCP | Pretoria renewed .101 after service restoration | [Failure](../evidence/dhcp-failed.png) · [Recovery](../evidence/dhcp-restored.png) |
| HTTP | PC0 rendered the custom intranet by hostname | [Captured](../evidence/intranet.webp) |
| Mail | Inter-office email was reported successful. Three client profiles are saved. | Reported |
| FTP | Cape Town retrieved metro.txt, 341 bytes | [Captured](../evidence/ftp-download.webp) |
| ACL 110 | Port 21 deny rule matched 12 packets. Permit rule matched 157. These are packet counts, not user sessions. | [Captured](../evidence/ftp-acl.png) |
| SSH | Remote login and later refusal from the employee workstation on AZURE-GW | [Login](../evidence/ssh-login.webp) · [Refusal](../evidence/ssh-refused.webp) |
| ACL 10 | All five saved running and startup configurations match. Each applies ACL 10 to VTY 0–4. | [Configured](../configs/) |

## Remaining acceptance checks

- From IT-ADMIN and an employee PC, initiate fresh SSH sessions to each branch and the ISP after the restriction. Record both results and the ACL counters. An existing session is insufficient.
- Retest FTP after applying ACL 110. Johannesburg and Cape Town should log in. Pretoria should reach 10.10.100.50 by ping but fail to open a new FTP session. Verify HTTP from Pretoria separately.
- Capture mail delivery and reply at both ends. Test HTTPS separately before claiming it works.
- After correcting the [open findings](design.md#open-findings), repeat DNS and DHCP checks on PC3.

## Useful checks

Run each command separately. At a router prompt use `show ip ospf neighbor`, `show ip route`, `show ip ssh`, `show users` and `show access-lists`. On AZURE-GW, `show ip interface gigabitEthernet0/1` should identify ACL 110 outbound.

On a branch PC, use `ipconfig /all`, `nslookup ftp.mzansi.test`, `ping 10.10.100.30` and `ping www.mzansi.test`. Open `http://www.mzansi.test` in the simulated browser to verify HTTP itself.
