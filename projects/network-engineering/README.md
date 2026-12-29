# Mzansi network engineering walkthroughs

**Walkthrough by Kopano Michael Matthews** · Pretoria, South Africa  
**Qualification** · Diploma in ICT (Applications Development), NQF 6, Sol Plaatje University  
**Specialisations** · Network engineering, network operations and software development  
**Professional development** · Cisco CCNA preparation in progress

### Start with a wrong turn in Cape Town

An FTP banner appeared, but the server rejected a known account. DNS had sent the client to the mail server. Both machines ran FTP. The [incident notes](../mzansi-metro-connect/docs/incidents.md) explain how that happened. The [transfer screenshot](../mzansi-metro-connect/evidence/ftp-download.webp) shows the final 341-byte download from the intended server.

[![Measured UDP replies during controlled service loss](03-noc/measured.svg)](03-noc/probes.csv)

**[Two-page lab report](Mzansi_Network_Lab_Results.pdf)** · [Six passing Linux jobs](https://github.com/KayX-ops/KayX-ops/actions/runs/52558487038) · [Run the labs](RUN.md)

### Five investigations

| Walkthrough | Measured in isolated labs | What the tests leave open |
|---|---|---|
| [03 · Should the ticket close?](03-noc/) | Live SNMP polling, Zabbix alarm and recovery, UDP syslog delivery and escalation | Continuous monitoring on a physical network |
| [04 · Which server replied?](04-packets/) | [30 captured frames](04-packets/pretoria-live.pcap) and [ten TShark checks](04-packets/observations.txt) | Why a retry occurred on a different network |
| [01 · Did the backup relay work?](01-campus/) | Tagged VLANs, LACP member loss, a fresh DHCP lease and a separate VRRP takeover | Cisco Rapid PVST+, HSRP and relay during gateway takeover |
| [02 · Why is the customer offline?](02-isp/) | OSPF withdrawal, floating static backup, PAT repair and PPPoE discovery | Authenticated MikroTik CHR session and IOS validation |
| [05 · Which interface did the admin use?](05-branch/) | WireGuard handshake, HTTPS controls, guest denial and SSH backup restore | Other traffic, hardware and full-image recovery |

Linux results use real packets on disposable virtual links. The Cisco and MikroTik design files are separate exercises. Native Packet Tracer projects are not included. Each linked job ran in an automated lab. Local measurements and the original PCAP have their own source records.

### Reproduce the evidence

Download [the repository ZIP](https://github.com/KayX-ops/KayX-ops/archive/refs/heads/main.zip) and extract it. Open projects/network-engineering/03-noc/dashboard.html in a browser for the synthetic replay. In projects/network-engineering, run these commands with Python 3.9 or newer. On Windows, py can replace python.

~~~sh
python verify.py
python scenarios.py
python 03-noc/watch.py --live
python 03-noc/events.py
python 04-packets/dns_trial.py
~~~

[Verification](verify.py) compares generated files and [model decisions](decisions.txt) with saved results. It uses temporary files and local UDP sockets. The [models](scenarios.py) represent selected decisions in these configurations. They cannot predict convergence times or replace platform tests.

For each device run, preserve the baseline, the single change, a working control and a timed retest after rollback. Keep credentials and private keys out of screenshots and exports.
