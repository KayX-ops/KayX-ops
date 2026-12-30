# The router can ping. Why is the customer still offline?

> **Result** · The customer’s web request succeeded over the backup link.  
> **How I checked** · After a three-second timeout, I corrected address translation on the backup link. The provider logged a successful HTTP 200 response.

[Network engineering](../) / ISP operations · Walkthrough 02

**Walkthrough by Michael Kopano Matthews** · Pretoria, South Africa  
**Qualification** · Diploma in ICT (Applications Development), NQF 6, Sol Plaatje University  
**Specialisations** · Network engineering, network operations and software development  
**Professional development** · Cisco CCNA preparation in progress

## The customer test caught a fault that ping missed

[Observed on Linux with BIRD OSPF and nftables](observations.txt) · [Reproduce the test](wan.sh)

| Step | Router observation | Customer observation |
|---|---|---|
| Primary | FULL adjacency and next hop 192.0.2.2 | HTTP 200 from translated source 192.0.2.1 |
| Primary disabled | Next hop 198.51.100.2 and one successful ping | HTTP timed out after 3,002 ms |
| PAT moved to backup | Same backup route | HTTP 200 from 198.51.100.1 |
| Rollback | Primary next hop restored | HTTP content available again |

The Linux lab sets the static route to a lower BIRD preference than OSPF. The IOS design below uses administrative distance. The numbers belong to different routing implementations. The test uses a manual PAT change and new TCP sessions. It does not preserve an established connection.

[PPPoE discovery](discovery.sh) also returned the [Pretoria concentrator and metro service](discovery.txt) over an isolated Linux Ethernet link. Discovery ends before authentication. A CHR session and address assignment remain open.

## Cisco design

After a primary failure, test from the customer PC as well as the edge router. A router-originated ping can use the backup interface address and never exercise the client’s translation rule.

### Follow one request to 203.0.113.10

1. **Read the prefix first.** The OSPF route and backup static route both cover the same /24. OSPF wins at distance 110. After withdrawal, the static route at 200 still covers the destination more specifically than the default.
2. **Compare the two interfaces.** The next hop is now 198.51.100.2 on Gi0/2. The PAT rule still names Gi0/1. Check a new session’s translated source and the provider’s return path.
3. **Verify the customer outcome.** After the manual switch, confirm the translated address is 198.51.100.1, then test HTTP by IP and name. If only the name fails, inspect the resolver before touching OSPF again.

[Four route decisions](../decisions.txt) include an unmatched destination that uses the default. The model checks the configured PAT address interface against the selected exit. Actual translation and continuity require a router trial.

---

**Packet Tracer design and MikroTik CHR extension.** Cisco and CHR validation pending. This exercise deliberately requires a manual PAT cutover.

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
| Shut edge Gi0/1 | Compare router ping to a fresh PC request | Static /24 via 198.51.100.2 on the backup, but the original translation rule targets the failed interface |
| Change PAT | Check the new source at ISP and reload portal.test | New sessions should use 198.51.100.1 |
| Break DNS | Temporarily change the PC resolver to 203.0.113.99 | HTTP by address should still work. Use nslookup portal.test against the failed resolver to avoid a browser cache hit, then restore .10 |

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

[Provider import](provider.rsc) · [Customer import](customer.rsc)

For imports, set the same temporary metroSecret variable in each private console, then run the matching import once. The commands below are an alternative manual build.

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
