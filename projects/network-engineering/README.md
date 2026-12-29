# Mzansi network engineering walkthroughs

**Walkthrough by Kopano Michael Matthews** · Pretoria, South Africa  
**Qualification** · Diploma in ICT (Applications Development), NQF 6, Sol Plaatje University  
**Specialisations** · Network engineering, network operations and software development  
**Professional development** · Cisco CCNA preparation in progress

### Start with a wrong turn in Cape Town

An FTP banner appeared, but the server rejected a known account. DNS had sent the client to the mail server. Both machines ran FTP. The [incident notes](../mzansi-metro-connect/docs/incidents.md) explain how that happened. The [transfer screenshot](../mzansi-metro-connect/evidence/ftp-download.webp) shows the final 341-byte download from the intended server.

[![Synthetic Pretoria outage timeline](03-noc/preview.svg)](03-noc/)

### Five investigations

| Walkthrough | What you can inspect now | What still needs a lab |
|---|---|---|
| [03 · Should the ticket close?](03-noc/) | Two local HTTP runs, UDP event replay and interactive sample history | Zabbix, SNMP polling and a real device feed |
| [04 · Which server replied?](04-packets/) | Four loopback DNS exchanges and 19 synthetic frames | Original wire capture and Wireshark review |
| [01 · Did the backup relay work?](01-campus/) | Three IOS configurations and gateway selection cases | Packet Tracer lease and failover evidence |
| [02 · Why is the customer offline?](02-isp/) | Route decisions and a manual translation change | IOS traffic tests and CHR session |
| [05 · Which interface did the admin use?](05-branch/) | Two firewall policies and eight Pretoria decisions | Tunnel handshake and live counters |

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
