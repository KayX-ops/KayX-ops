# Michael Kopano Matthews

**Software developer · Pretoria, South Africa · Open to junior developer roles**

I build web applications with C#, ASP.NET Core, React and SQL Server. I completed my Diploma in ICT (Applications Development) at Sol Plaatje University. I’m also studying for the Cisco CCNA to better understand what happens between a browser and the services it depends on.

## Software development

### [Mzansi CloudOps 365](https://github.com/KayX-ops/MzansiCloudOps365)

Three organisations share one database. How do you keep an administrator’s access limited to the right workspaces?

I chose to check membership in the ASP.NET Core API on every workspace request. When browser sign-ins and API tests gave different results, I compared HTTP responses with SQL Server records to separate authentication failures from errors loading a workspace.

[Architecture](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/ARCHITECTURE.md) · [Testing](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/TESTING.md) · [Security review](https://github.com/KayX-ops/MzansiCloudOps365/blob/main/SECURITY.md)

| Project | What I built | Stack |
| --- | --- | --- |
| [Spaza Tech Management](https://github.com/KayX-ops/Spaza-Tech-Management) | An inventory and sales application for a spaza shop. | React, ASP.NET Core Web API, SQL Server |
| [Service Delivery Tracker](https://github.com/KayX-ops/service-delivery-tracker) | A prototype that gives residents a reference number to track a reported issue through to resolution. | Python, Django, HTML, CSS |

## Networking and troubleshooting

### [Mzansi Metro Connect](https://github.com/KayX-ops/KayX-ops/tree/main/projects/mzansi-metro-connect)

I connected Johannesburg, Pretoria and Cape Town in a 22-device Cisco Packet Tracer lab. I configured OSPF, centralised DHCP and DNS, and restricted router administration to a dedicated workstation.

One FTP connection reached a server that rejected the username. A DNS lookup showed that the client was talking to the mail server, which also had FTP enabled. After correcting the record, I verified the file transfer from Cape Town.

[Topology](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/assets/topology.png) · [Case study (PDF)](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/assets/Mzansi_Metro_Case_Study.pdf) · [Incident reports](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/docs/incidents.md) · [Test evidence](https://github.com/KayX-ops/KayX-ops/blob/main/projects/mzansi-metro-connect/docs/verification.md)
