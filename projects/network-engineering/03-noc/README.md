# Mzansi Network Operations Centre

![Two interruptions on a simulated ten-minute branch circuit](preview.svg)

**[Download the interactive replay](https://raw.githubusercontent.com/KayX-ops/KayX-ops/main/projects/network-engineering/03-noc/dashboard.html)** · [Local service measurements](measured.csv) · [Python monitor](watch.py)

Save dashboard.html and open it in a browser. Replay the ten minutes or drag the slider to minute two. The counters, log messages and probe batches in [link.csv](link.csv) are simulated. No remote assets or sign-in required.

### Incident PTA-03 · Intermittent connectivity

At +120 s, two probes fail and inbound traffic reaches 88% of 10 Mbps. The next sample shows a link-down event. The first outage lasts 120 seconds, the second 60. The link returns at +540 s. Eight of eleven windows have a reply. That fraction measures sample availability. It is too small a dataset for an SLA claim.

**Shift handover** — Escalate the recurring flap to transport support. Attach both timestamps, ask for peer-interface counters and optical levels, and keep the incident open until service stays stable. High utilisation before the first outage alone cannot establish the cause.

### Reproduce locally

From this folder with Python 3.9 or newer, run the following commands.

~~~sh
python watch.py
python build.py
python watch.py --live
~~~

The last command starts an HTTP service on loopback, checks once per second and deliberately stops it for two samples. The console raises DOWN and UP events and writes local-results.csv. The [recorded local test](measured.csv) detected failure at 3015 ms and recovery at 5017 ms. This measures local HTTP health, separate from the simulated ICMP loss above.

### Zabbix and Linux integration plan · pending device validation

1. On an isolated Linux Zabbix server, add a lab router with an SNMP interface and read-only SNMPv3 authPriv credentials stored outside Git. Link ICMP Ping and a compatible network device template.
2. Collect icmpping, icmppingloss and icmppingsec every minute. Map ifName to the correct interface index before sampling ifHCInOctets. Divide the change in octets by elapsed seconds, multiply by eight and divide by link speed for utilisation. Skip resets as watch.py does.
3. Send device syslog to a private Linux collector. Have the active Zabbix agent tail its dedicated router log with logrt. Align time zones, then compare interface state changes with reachability events.
4. For the device trial, trigger after two missed windows, notify the lab operator and escalate after five minutes. Confirm two successful polls and an application check before closure. The offline replay flags the first miss to expose short outages.
5. Export the event timeline and a redacted graph. Compare time to detect with time to restore. MTTR here averages first detected failure to first successful sample across closed incidents.
