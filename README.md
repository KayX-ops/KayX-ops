![Michael Kopano Matthews — Pretoria, South Africa. Network support and software development.](https://raw.githubusercontent.com/KayX-ops/KayX-ops/main/profile/metro-motion.svg)

**Open to junior network support, NOC and software development roles** · Pretoria, South Africa

I’m Michael, based in Pretoria. I completed a **Diploma in ICT (Applications Development), NQF 6** at Sol Plaatje University. My focus is network engineering, network operations and software development. I’m studying for the Cisco CCNA.

My [five network walkthroughs](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering) are credited to **Kopano Michael Matthews**. Start with the [Cape Town FTP transfer](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/evidence/ftp-download.webp) and the [DNS test that recreates the wrong answer](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/04-packets).

| Selected work | What you can see without installing anything |
| --- | --- |
| **[Network engineering · 5 labs](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering)** | [NOC replay and local outage test](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/03-noc) · [Wireshark investigation](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/04-packets) · [Campus](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/01-campus) · [ISP](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/02-isp) · [Secure branch](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/05-branch) |
| **Network support** · Mzansi Metro Connect | [Four-page case study](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/assets/Mzansi_Metro_Case_Study.pdf) · [OSPF route recovery](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/evidence/ospf-recovery.png) |
| **IT support** · Packet Tracer labs | [Three troubleshooting exercises](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-support) with fixes and rollback steps |
| **Software development** · Mzansi CloudOps 365 | [Dashboard screenshot](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/docs/images/overview.png) · [Source code](https://github.com/KayX-ops/MzansiCloudOps365) · [Test results](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/TESTING.md) |

## How long was the branch offline?

[![Pretoria WAN replay with two simulated outages](https://raw.githubusercontent.com/KayX-ops/KayX-ops/main/projects/network-engineering/03-noc/preview.svg)](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/03-noc)

The [simulated branch timeline](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/03-noc) ends with the link up. Scroll back to minutes three and eight and you’ll see why the incident still needs attention. The second failure triggers an escalation.

I keep the [local HTTP measurements](https://github.com/KayX-ops/KayX-ops/blob/main/projects/network-engineering/03-noc/repeat.csv) separate from that replay. The monitor deliberately takes a temporary service offline for two polls. You can run it without a router or a cloud account.

## Mzansi Metro Connect · The wrong server said hello

In [Mzansi Metro Connect](https://github.com/KayX-ops/KayX-ops/tree/main/projects/mzansi-metro-connect), the server welcomed my Cape Town FTP client, then rejected a username I knew existed. The clue was in the last octet. DNS sent me to **.40**, the mail server, which also had FTP enabled. The account lived on **.50**. After correcting the record I downloaded `metro.txt` from Cape Town.

That was one of four cases I documented across a 22-device Packet Tracer network linking Johannesburg, Pretoria and Cape Town.

[Network map](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/assets/topology.png) · [Incident journal](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/docs/incidents.md) · [Test evidence](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/docs/verification.md)

I’ve shared the network diagrams, configuration excerpts and test evidence. I’ve kept the original Packet Tracer file private.

## Three network support cases

I designed three faults you can recreate in Cisco Packet Tracer. Each guide includes a starting configuration, a fix and a way to undo it.

| Case | The question I wanted to answer |
| --- | --- |
| 🟦 [01 · Branch activation](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-support/01-Branch-activation) | Can I bring Finance online without dropping Sales from the trunk? |
| 🟨 [02 · WAN continuity](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-support/02-WAN-continuity) | What happens if only one router knows the way back? |
| 🟪 [03 · Guest isolation](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-support/03-Guest-isolation) | Why does a guest reach a staff PC when a deny rule is already there? |

[Packet Tracer build guides](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-support) · [29 offline Python checks](https://github.com/KayX-ops/KayX-ops/blob/main/projects/network-support/checks.txt)

## Software development

### [Mzansi CloudOps 365](https://github.com/KayX-ops/MzansiCloudOps365)

I built a local Windows app for managing IT assets and investigating simulated incidents. Three organisations share one SQL Server database. How do you keep an administrator’s access limited to the right workspaces?

I chose to check membership in the ASP.NET Core API on every workspace request. When browser sign-ins and API tests gave different results, I compared HTTP responses with SQL Server records to separate authentication failures from errors loading a workspace.

[Architecture](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/ARCHITECTURE.md) · [Testing](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/TESTING.md) · [Security review](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/SECURITY.md)

| Project | What I built | Stack |
| --- | --- | --- |
| [Spaza Tech Management](https://github.com/KayX-ops/Spaza-Tech-Management) | An inventory and sales application for a spaza shop. | React, ASP.NET Core Web API, SQL Server |
| [Service Delivery Tracker](https://github.com/KayX-ops/service-delivery-tracker) | A prototype that gives residents a reference number to track a reported issue through to resolution. | Python, Django, HTML, CSS |
