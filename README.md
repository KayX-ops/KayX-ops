[![Michael Kopano Matthews | 13 projects and cases, 7 CI jobs passed and 3 connected cities. Open the interactive engineering portfolio.](https://raw.githubusercontent.com/KayX-ops/KayX-ops/main/profile/engineering.svg)](https://kayx-ops.github.io/)

**[Start here · Four project demos](https://kayx-ops.github.io/#featured)** · **[Download CV (PDF)](https://github.com/KayX-ops/KayX-ops/raw/refs/heads/main/profile/Michael-Matthews-CV.pdf)** · [LinkedIn](https://www.linkedin.com/in/kopano-michael-5a77912a9/) · [Technical skills](https://kayx-ops.github.io/#skills)

**Open to graduate and junior roles in software development, IT support and network operations** · Pretoria, South Africa

I build web applications and investigate what happens between a user’s device and the server. I completed my **Diploma in ICT (Applications Development), NQF 6** at Sol Plaatje University in 2026 and I’m preparing for the Cisco CCNA.

## Featured projects

Choose a role to explore a project. Each demo opens in your browser. The GitHub links lead to the code, lab notes or test results.

### Network operations · Pretoria Branch Recovery

**The till was back online in 3.869 seconds.** In a Linux lab, the router still answered pings while orders failed. The controller tested the backup link and switched traffic.

[Replay the outage](https://kayx-ops.github.io/#flagship) · [View on GitHub](https://github.com/KayX-ops/KayX-ops/tree/main/projects/branch-recovery)

### Network monitoring · Mzansi NOC

**The alert cleared 44 seconds after it opened.** I paused a monitored device and brought it back online. The replay uses the opening and closing times from the Zabbix event log.

[Replay the alert](https://kayx-ops.github.io/#noc-replay) · [View on GitHub](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/03-noc)

### IT support · Mzansi Metro Connect

**A Cape Town user could download files again.** The server name pointed to the wrong machine. I corrected the address and verified the download in Cisco Packet Tracer.

[Follow the fix](https://kayx-ops.github.io/#metro-case) · [View on GitHub](https://github.com/KayX-ops/KayX-ops/tree/main/projects/mzansi-metro-connect)

### Application support · Mzansi CloudOps 365

**A missing return route stopped replies.** In this browser simulation, remove a route and restore it to see exactly where traffic stops and when it recovers.

[Try the simulation](https://kayx-ops.github.io/MzansiCloudOps365/#lab) · [View on GitHub](https://github.com/KayX-ops/MzansiCloudOps365)

[![Mzansi lab verification](https://github.com/KayX-ops/KayX-ops/actions/workflows/mzansi-labs.yml/badge.svg)](https://github.com/KayX-ops/KayX-ops/actions/workflows/mzansi-labs.yml) [![Pretoria branch recovery](https://github.com/KayX-ops/KayX-ops/actions/workflows/branch-recovery.yml/badge.svg)](https://github.com/KayX-ops/KayX-ops/actions/workflows/branch-recovery.yml)

## Flagship · [Pretoria Branch Recovery](https://kayx-ops.github.io/#flagship)

**The router could ping. The till couldn’t reach the ordering service.** In a Linux branch lab, four faults triggered automatic WAN failover. When both paths were blocked, the controller logged an escalation and held the route. The test harness then removed the block. The HTTP test took **3.869 seconds** from fault injection to verified recovery.

[Replay all five incidents](https://kayx-ops.github.io/#flagship) · [Inspect the controller and logs](https://github.com/KayX-ops/KayX-ops/tree/main/projects/branch-recovery) · [Check the measured results](https://github.com/KayX-ops/KayX-ops/actions/runs/52651812378)

## Network labs and software demos

[Read the two-page network lab report](https://github.com/KayX-ops/KayX-ops/blob/main/projects/network-engineering/Mzansi_Network_Lab_Results.pdf) · [Inspect the 30-frame capture](https://github.com/KayX-ops/KayX-ops/blob/main/projects/network-engineering/04-packets/frames.txt) · [See the six passing Linux checks](https://github.com/KayX-ops/KayX-ops/actions/runs/52558487038)

| Selected work | What you can see without installing anything |
| --- | --- |
| **[Network engineering · 5 labs](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering)** | [Zabbix and outage tests](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/03-noc) · [Wireshark investigation](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/04-packets) · [Campus](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/01-campus) · [ISP](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/02-isp) · [Secure branch](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-engineering/05-branch) |
| **Network support** · Mzansi Metro Connect | [Four-page case study](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/assets/Mzansi_Metro_Case_Study.pdf) · [OSPF route recovery](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/evidence/ospf-recovery.png) |
| **IT support** · Packet Tracer labs | [Three troubleshooting exercises](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-support) with fixes and rollback steps |
| **Software development** · Mzansi CloudOps 365 | [Dashboard screenshot](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/docs/images/overview.png) · [Source code](https://github.com/KayX-ops/MzansiCloudOps365) · [Test results](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/TESTING.md) |

## ISP lab · Why the backup route needed a PAT change

The backup route was working, but the translation rule still pointed to the failed interface. The customer’s request timed out after 3,002 ms. After a manual PAT change, the provider saw [HTTP 200 from the backup address](https://github.com/KayX-ops/KayX-ops/blob/main/projects/network-engineering/02-isp/observations.txt).

[![Measured replies from a controlled UDP probe test](https://raw.githubusercontent.com/KayX-ops/KayX-ops/main/projects/network-engineering/03-noc/measured.svg)](https://github.com/KayX-ops/KayX-ops/blob/main/projects/network-engineering/03-noc/probes.csv)

In a separate [Zabbix test](https://github.com/KayX-ops/KayX-ops/blob/main/projects/network-engineering/03-noc/observations.txt), pausing the monitored Linux endpoint triggered a missing-data alarm. The alarm cleared 44 seconds after it opened. The [five walkthroughs](https://github.com/KayX-ops/KayX-ops/blob/main/projects/network-engineering/README.md) include the test conditions, commands and limitations.

## Mzansi Metro Connect · The wrong server said hello

In [Mzansi Metro Connect](https://github.com/KayX-ops/KayX-ops/tree/main/projects/mzansi-metro-connect), the server welcomed my Cape Town FTP client, then rejected a username I knew existed. The clue was in the last octet. DNS sent me to **.40**, the mail server, which also had FTP enabled. The account lived on **.50**. After correcting the record I downloaded `metro.txt` from Cape Town.

That was one of four cases I documented across a 22-device Packet Tracer network linking Johannesburg, Pretoria and Cape Town.

[Network map](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/assets/topology.png) · [Incident journal](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/docs/incidents.md) · [Test evidence](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/docs/verification.md)

I’ve shared the network diagrams, configuration excerpts and test evidence. I’ve kept the original Packet Tracer file private.

## Three network support cases

Each Packet Tracer guide includes a starting configuration, a fix and rollback steps. The 29 checks below model forwarding in Python. They do not run Cisco IOS or Packet Tracer.

| Case | The question I wanted to answer |
| --- | --- |
| 🟦 [01 · Branch activation](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-support/01-Branch-activation) | Can I bring Finance online without dropping Sales from the trunk? |
| 🟨 [02 · WAN continuity](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-support/02-WAN-continuity) | What happens if only one router knows the way back? |
| 🟪 [03 · Guest isolation](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-support/03-Guest-isolation) | Why does a guest reach a staff PC when a deny rule is already there? |

[Packet Tracer build guides](https://github.com/KayX-ops/KayX-ops/tree/main/projects/network-support) · [29 offline Python checks](https://github.com/KayX-ops/KayX-ops/blob/main/projects/network-support/checks.txt)

## Software development

### [Mzansi CloudOps 365](https://github.com/KayX-ops/MzansiCloudOps365)

I built a local Windows web app for managing IT assets and investigating simulated incidents. Three organisations share one SQL Server database. How do you keep an administrator’s access limited to the right workspaces?

I chose to check membership in the ASP.NET Core API on every workspace request. When browser sign-ins and API tests gave different results, I compared HTTP responses with SQL Server records to separate authentication failures from errors loading a workspace.

[Architecture](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/ARCHITECTURE.md) · [Testing](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/TESTING.md) · [Security review](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/SECURITY.md)

| Project | What I built | Stack |
| --- | --- | --- |
| [Spaza Tech Management](https://github.com/KayX-ops/Spaza-Tech-Management) | Record a sale and check updated stock in a [runnable local demo](https://github.com/KayX-ops/Spaza-Tech-Management#run-the-local-demo). | React, ASP.NET Core Web API, SQL Server |
| [Service Delivery Tracker](https://github.com/KayX-ops/service-delivery-tracker) | A prototype that gives residents a reference number to track a reported issue through to resolution. | Python, Django, HTML, CSS |
