# Mzansi Network Engineering

Five independent lab projects covering a branch connection from the access switch to the application. Start with the **[NOC replay](03-noc/)** to follow a ten-minute incident or inspect the [recorded loopback measurements](03-noc/measured.csv).

[![Pretoria link replay, synthetic data](03-noc/preview.svg)](03-noc/)

| Lab | Operational question | Available evidence |
|---|---|---|
| [03 · Network Operations Centre](03-noc/) | How long did the outage last? | Interactive offline replay, Python health monitor and measured local HTTP interruption. Zabbix integration planned. |
| [04 · Packet investigation](04-packets/) | Why does a lookup fail when the gateway responds? | Generated PCAP, filters and frame-by-frame analysis. |
| [01 · Enterprise Campus](01-campus/) | Can Finance renew a lease during a gateway failure? | Three IOS configurations and a failover test plan. |
| [02 · ISP Operations](02-isp/) | Why can the router reach the server while a customer cannot? | OSPF, floating routes, manual PAT recovery and a separate CHR PPPoE lab. |
| [05 · Secure Branch](05-branch/) | Can guests reach only the intended portal? | WireGuard peer plan, nftables policy and access tests. |

### Run the collection

Download [the repository ZIP](https://github.com/KayX-ops/KayX-ops/archive/refs/heads/main.zip) and extract it. Open projects/network-engineering/03-noc/dashboard.html in a browser. From projects/network-engineering, use Python 3.9+ for the following commands. On Windows, py can replace python.

~~~sh
python verify.py
python 03-noc/watch.py --live
python 04-packets/generate.py
~~~

The offline checks cover data, packet structure and configuration consistency. Cisco, RouterOS, Zabbix and Linux firewall deployments still require platform validation. These are lab exercises. No production network or customer data is included.

### Evidence record for each device run

Record the date, platform version, topology and baseline. Change one variable, capture the symptom and a working control, then record the fix, rollback and retest. Label expected and observed results separately. Remove credentials, keys and identifiers before sharing.
