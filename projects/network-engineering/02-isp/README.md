# Mzansi ISP Operations · The route came back. Did the customer?

**Packet Tracer design and MikroTik CHR extension.** Device validation pending. This exercise deliberately requires a manual PAT cutover.

~~~mermaid
flowchart LR
 PC[Customer PC] --- E[PTA edge]
 E ---|OSPF primary| P[Provider]
 E ---|Static backup| P
 P --- D[DNS and HTTP]
~~~

On two simulated Cisco 2911s, connect matching Gi0/1 ports and matching Gi0/2 ports. Attach a PC and a Server-PT to the respective Gi0/0 ports. Paste [edge](edge.cfg) and [provider](provider.cfg) into global configuration mode. Configure the PC as 10.20.0.10/24 via 10.20.0.1 with DNS 203.0.113.10. Set the server to 203.0.113.10/24 via 203.0.113.1. Enable HTTP and DNS with an A record for portal.test pointing to the server.

| Stage | Evidence to collect | Expected observation |
|---|---|---|
| Normal | show ip ospf neighbor, show ip route, show ip nat translations after browsing | FULL adjacency, OSPF /24, translated client on 192.0.2.1 |
| Shut edge Gi0/1 | Compare router ping to a fresh PC request | Static /24 via .2 on the backup, but the original translation rule targets the failed interface |
| Change PAT | Check the new source at ISP and reload portal.test | New sessions should use 198.51.100.1 |
| Break DNS | Temporarily change the PC resolver to 203.0.113.99 | HTTP by address should still work. Test a fresh lookup, then restore .10 |

OSPF distance 110 beats the floating route at 200 for the same /24. The default is less specific. Do not advertise the private LAN to the provider. For the simulated cutover, stop client traffic and use these commands from privileged EXEC in the disposable lab only. Clearing translations interrupts existing sessions.

~~~text
clear ip nat translation *
configure terminal
no ip nat inside source list 1 interface GigabitEthernet0/1 overload
ip nat inside source list 1 interface GigabitEthernet0/2 overload
end
~~~

Restore Gi0/1, wait for OSPF, repeat the cutover with interface numbers exchanged, and verify both DNS and HTTP. Record routing recovery separately from application recovery.

### Separate PPPoE access segment · RouterOS v7

Connect ether2 on two clean CHR VMs using an isolated virtual switch. Leave management on a separate adapter. Substitute a unique disposable secret on both devices. Keep local exports private.

~~~text
# Provider
/ip pool add name=leases ranges=10.88.0.10-10.88.0.19
/ppp profile add name=access-lab local-address=10.88.0.1 remote-address=leases
/ppp secret add name=pta01 password="<replace-locally>" service=pppoe profile=access-lab
/interface pppoe-server server add interface=ether2 service-name=metro default-profile=access-lab disabled=no

# Customer
/interface pppoe-client add name=metro-client interface=ether2 service-name=metro user=pta01 password="<replace-locally>" add-default-route=no disabled=no
/interface pppoe-client monitor metro-client once
/ping 10.88.0.1 count=4
~~~

Check /ppp active print on the provider. Change only the service name on the client and reconnect. Compare the discovery failure with an authenticated session. Restore metro and verify a pool lease. Revert both VMs to their clean snapshots.
