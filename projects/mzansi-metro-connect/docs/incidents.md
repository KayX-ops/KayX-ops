# Troubleshooting journal

[Overview](../README.md) · [Verification matrix](verification.md)

These notes distinguish faults encountered during the build from deliberate outage tests. The screenshots show individual observations. The recovery times were not measured.

## FTP login failure

**Symptom.** The client reached an FTP welcome banner, then received “No such Account” before the password prompt. The expected account was visible on AZ-FTP.

**Investigation.** I checked the destination with `nslookup ftp.mzansi.test`. It returned 10.10.100.40, the mail server. FTP was enabled on that server too, so the connection succeeded even though the account belonged to another machine. An intermediate lookup returned both .40 and .50. A successful login alone could have hidden that remaining error.

**Recovery.** The final saved DNS database has one FTP A record pointing to 10.10.100.50. A [Cape Town lookup and transfer](../evidence/ftp-download.webp) shows that address and a completed 341-byte download of metro.txt. The size matched the upload. No checksum comparison was recorded.

**Lesson.** When a service responds but rejects a known account, verify the destination IP before resetting credentials. Disable FTP on hosts that do not provide file sharing.

## Cape Town WAN link loss

**Trigger.** The cable between CPT-RTR Gi0/1 and WAN-SW Fa0/2 was removed accidentally. The Cape Town LAN remained physically connected to its router.

**Recovery.** I reconnected the link and checked `show ip interface brief`, `show ip ospf neighbor` and `show ip route`. The [recovery capture](../evidence/ospf-recovery.png) shows both routed interfaces up/up and routes to 10.10.10.0/24, 10.10.20.0/24 and 10.10.100.0/24.

**Interpretation.** Azure was DR and ISP was BDR in the recovered state. Cape Town formed FULL adjacencies with both. The two other DROTHER neighbours remained in 2WAY, which is expected on this broadcast segment. The lab demonstrates reconvergence after physical restoration. No alternate WAN path carried traffic during the outage.

## DNS service stopped

**Test.** I switched off DNS and compared two operations from PC0. The [direct ping to 10.10.100.30](../evidence/dns-ip-test.png) received four replies. A [lookup for www.mzansi.test](../evidence/dns-timeout.png) timed out against 10.10.100.10 after 15 seconds.

**Diagnosis.** The IP path to the web host was intact. The lookup failed independently. ICMP replies alone do not verify HTTP.

**Recovery.** After enabling DNS, the [lookup returned 10.10.100.30 and the hostname ping received four replies](../evidence/dns-restored.png).

## DHCP service stopped

**Test.** An initial renewal returned a valid lease, so I repeated the test with DHCP disabled. On Pretoria PC7 I released the lease, requested another and inspected FastEthernet0. The [renewal failed](../evidence/dhcp-failed.png). Its IPv4 address, mask, gateway and DNS were all 0.0.0.0. No link-local IPv4 address appeared in this capture.

**Control.** [Johannesburg PC0 still received four replies](../evidence/dhcp-existing.png) using its existing configuration. This explains why different users can report different symptoms during the same outage.

**Recovery.** I enabled DHCP and renewed PC7. It received 10.10.20.101/24, gateway 10.10.20.1 and DNS 10.10.100.10. The [follow-up hostname ping](../evidence/dhcp-restored.png) received four replies.
