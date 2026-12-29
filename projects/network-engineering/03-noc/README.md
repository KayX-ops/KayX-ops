# The link is up. Should the ticket close?

[Network engineering](../) / Network operations · Walkthrough 03

**Walkthrough by Kopano Michael Matthews** · Pretoria, South Africa  
**Qualification** · Diploma in ICT (Applications Development), NQF 6, Sol Plaatje University  
**Specialisations** · Network engineering, network operations and software development  
**Professional development** · Cisco CCNA preparation in progress

At minute nine the dashboard says UP. A shift handover based only on that last reading misses a second outage five minutes after the first began.

### Reconstruct the shift

1. **Minute two.** Eight of ten probes return. The byte counter increases by 66,000,000 in 60 seconds. At 10 Mbps that is 88% inbound utilisation. Check the far end before attributing the next outage to congestion.
2. **Minutes three to five.** Two consecutive batches fail. Count one outage lasting 120 seconds. Counting both failed batches as separate outages would distort the average.
3. **Minutes eight to nine.** A second interruption lasts 60 seconds. The [UDP event log](event-log.txt) escalates at +480 s. Mean detected recovery is (120 + 60) / 2 = 90 seconds. Eight of eleven batches had at least one reply, but only 78 of 110 individual probes returned.

**Handover** · Service has returned. Keep the incident open for the repeated flap. Ask transport support for remote interface errors and optical levels at +180 s and +480 s. The replay cannot identify the physical cause.

---

![Two interruptions on a simulated ten-minute branch circuit](preview.svg)

**[Open the standalone dashboard file](https://raw.githubusercontent.com/KayX-ops/KayX-ops/main/projects/network-engineering/03-noc/dashboard.html)** · [Local service measurements](measured.csv) · [Python monitor](watch.py)

If GitHub shows HTML source, use [the repository ZIP](https://github.com/KayX-ops/KayX-ops/archive/refs/heads/main.zip), extract it and open projects/network-engineering/03-noc/dashboard.html in a browser. Replay the ten minutes or drag the slider to minute two. The counters, log messages and probe batches in [link.csv](link.csv) are simulated. No remote assets or sign-in required.

### Reproduce locally

From this folder with Python 3.9 or newer, run the following commands.

~~~sh
python watch.py
python build.py
python events.py
python watch.py --live
~~~

The [event relay](events.py) sends five synthetic syslog messages through a pair of local UDP sockets. The [recorded output](event-log.txt) escalates the second down transition within ten minutes. A second missed poll during the same incident does not open another ticket.

The last command starts an HTTP service on loopback, checks once per second and deliberately stops it for two samples. The console raises DOWN and UP events and writes local-results.csv. The [recorded local test](measured.csv) detected failure at 3015 ms and recovery at 5017 ms. This measures local HTTP health, separate from the simulated ICMP loss above.

A [repeat run](repeat.csv) measured 5068 − 3022 = **2046 ms**. Each run deliberately misses two polls. The two measurements differ by 44 ms. The polling interval limits timing precision. Neither test measures a physical circuit.

### Zabbix and Linux integration plan · pending device validation

1. On an isolated Linux Zabbix server, add a lab router with an SNMP interface and read-only SNMPv3 authPriv credentials stored outside Git. Link ICMP Ping and a compatible network device template.
2. Collect icmpping, icmppingloss and icmppingsec every minute. Map ifName to the correct interface index before sampling ifHCInOctets. Divide the change in octets by elapsed seconds, multiply by eight and divide by link speed for utilisation. Skip resets as watch.py does.
3. Send device syslog to a private Linux collector. Have the active Zabbix agent tail its dedicated router log with logrt. Align time zones, then compare interface state changes with reachability events.
4. For the device trial, trigger after two missed windows, notify the lab operator and escalate after five minutes. Confirm two successful polls and an application check before closure. The offline replay flags the first miss to expose short outages.
5. Export the event timeline and a redacted graph. Compare time to detect with time to restore. MTTR here averages first detected failure to first successful sample across closed incidents.
