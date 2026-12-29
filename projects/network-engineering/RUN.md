# Reproduce the Mzansi network tests

**Kopano Michael Matthews** · Network engineering, network operations and software development  
Diploma in ICT (Applications Development), NQF 6 · Sol Plaatje University · CCNA preparation in progress

The [workflow](../../.github/workflows/mzansi-labs.yml) is the reference environment. Each job gets a new Ubuntu runner and a read-only repository token. It needs no customer data, cloud subscription or stored lab secret. Inspect the saved observations in the project folders without running privileged commands.

For a local run, use an expendable Ubuntu 24.04 VM with Linux network namespaces and the WireGuard kernel module. Work from projects/network-engineering. The shell labs need root inside that VM. They create and remove temporary namespaces. Use a clean snapshot, not a workstation or existing router. The lab package installation may start host services.

~~~sh
sudo apt-get update
sudo apt-get install -y iproute2 iputils-ping curl openssl openssh-server wireguard-tools nftables busybox dnsmasq-base dnsutils tcpdump tshark bird2 keepalived pppoe ppp
python3 verify.py
sudo bash 01-campus/switching.sh
sudo bash 01-campus/gateway.sh
sudo bash 02-isp/wan.sh
sudo bash 02-isp/discovery.sh
python3 03-noc/live_linux.py
sudo bash 04-packets/capture.sh
sudo bash 05-branch/branch.sh
~~~

For Zabbix, install Docker Engine and Compose v2 on the disposable Linux host. Run **bash 03-noc/zabbix/run.sh** from this directory. The script creates a uniquely named Compose project, a temporary PostgreSQL database, the Zabbix server and frontend, and an SNMP endpoint. It binds the web UI to a random loopback port for the commissioning script. Only the disposable database uses the initial vendor login. The SNMPv2c read string is temporary and confined to the isolated network. Never reuse this setup as a production deployment. Exit removes the project and its database.

| Test | Acceptance condition |
|---|---|
| Switching | Two active members become one. Finance gets a fresh lease and reaches Sales. Both members return. |
| Virtual gateway | The only owner changes from one to two and back. Check the service IP each time. |
| Provider | HTTP succeeds, fails during PAT mismatch and succeeds after manual cutover and rollback. |
| PPPoE | Check the concentrator name and service. Discovery alone cannot verify credentials. |
| Monitoring | Compare live counters, alerts and recovery with the recorded sample. Timings vary. |
| Packets | Read the capture directory printed on exit. Verify a retry, successful HTTP and the final ping. |
| Branch | Require positive HTTPS controls, two guest denials, a restricted SSH export and a successful restore. |

The Cisco .cfg files and RouterOS .rsc imports belong to separate vendor exercises. They are not dependencies for these Linux tests.
