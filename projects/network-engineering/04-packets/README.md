# A DNS reply arrived. Where did it send the client?

> **Result** · The web request succeeded after a 1.024-second retry.  
> **How I checked** · A test rule dropped the first connection attempt. The capture showed a successful retry and a final ping reply after I removed the rule.

[Network engineering](../) / Packet analysis · Walkthrough 04

**Walkthrough by Michael Kopano Matthews** · Pretoria, South Africa  
**Qualification** · Diploma in ICT (Applications Development), NQF 6, Sol Plaatje University  
**Specialisations** · Network engineering, network operations and software development  
**Professional development** · Cisco CCNA preparation in progress

## Live capture · 30 frames

**[Download the original Wireshark PCAP](https://raw.githubusercontent.com/KayX-ops/KayX-ops/main/projects/network-engineering/04-packets/pretoria-live.pcap)** · [Read frame summaries](frames.txt) · [TShark checks](observations.txt) · [Reproduce](capture.sh)

This capture came from the client interface between two isolated Linux namespaces. A temporary rule dropped one ping and the first connection attempt. The kernel reported zero dropped capture packets.

| Frames | What to check in Wireshark |
|---|---|
| 1–4 | DHCP Discover, Offer, Request and ACK for 192.0.2.25 |
| 5–10 | ARP resolves the server, then two echo requests receive replies |
| 11–14 | Compare missing.test (NXDOMAIN) with portal.test (192.0.2.1) |
| 15 | One echo request has no corresponding reply |
| 16–19 | The first SYN goes unanswered. Frame 17 retries after 1.024 seconds. SYN-ACK and ACK follow. |
| 20–24 | The GET completes with HTTP 200 |
| 29–30 | A fresh echo request succeeds after the rule is removed |

The packet file establishes a retry. The [server-side rule](capture.sh) explains why it happened in this controlled experiment. The exercise below uses a different trace and different frame numbers.

## Separate 19-frame training exercise

The [Cape Town FTP incident](../../mzansi-metro-connect/docs/incidents.md) and this exercise show two different DNS failures. One returned a reachable but unintended host. The other returned an explicit negative response.

### Read the evidence in order

1. **Start at frame 13.** The resolver returns NXDOMAIN. Compare the exact spelling of payrl.test with the name supplied by the application owner. A timeout would leave a different trail.
2. **Move back to frame 6.** The gateway answered ARP. That establishes local reachability at that instant. It cannot prove the payroll service was available.
3. **Separate the TCP stream.** Frames 14–19 go to the gateway on port 8080. The repeated eight bytes deserve investigation, but that stream does not establish why the earlier name failed.

[Run the companion DNS trial](dns_trial.py) to see how a successful DNS response can also send the client to the wrong server.

---

**[Download pretoria.pcap](https://raw.githubusercontent.com/KayX-ops/KayX-ops/main/projects/network-engineering/04-packets/pretoria.pcap)** and open it with Wireshark. This is a 19-frame synthetic Ethernet trace with illustrative timing. [The generator](generate.py) uses Python's standard library and sends nothing.

A user reports that payroll is unavailable. First decide whether the client acquired an address. Then check the gateway, the queried name and the separate TCP test to the gateway. Which failure does the trace actually prove?

| Display filter | Question |
| --- | --- |
| udp.port == 67 | Which address did the DHCP server acknowledge? |
| arp | Who owns the default gateway address? |
| icmp | Which sequence number lacks a reply? |
| dns.flags.rcode == 3 | What exact name did the resolver reject? |
| tcp.port == 8080 | Which frames establish the session? |
| tcp.analysis.retransmission | Compare sequence ranges manually if heuristics differ. |

<details><summary>Investigation notes and frame references</summary>

1. Frames 1–4 carry Discover, Offer, Request and ACK for 192.0.2.25/24. Frames 5–6 resolve 192.0.2.1 to 02:00:00:00:00:01.
2. Frames 7–11 contain three echo requests. Only sequences 1 and 3 have replies. One missing response in this capture cannot establish the location or cause of loss.
3. Frames 12–13 return NXDOMAIN for **payrl.test**. Verify the spelling with the application owner before changing DNS. The resolver responded.
4. Frames 14–16 complete SYN, SYN-ACK and ACK. Frames 17–18 repeat the same eight bytes at absolute sequence 101. Frame 19 acknowledges 109. A delayed or lost ACK could also account for the repeat. This separate TCP session cannot establish payroll availability.

</details>

### Why a successful DNS answer can still fail

In [Metro Connect](../../mzansi-metro-connect/docs/incidents.md), the Cape Town client reached the mail server on .40. A later lookup included both .40 and .50. For this single-server test, the acceptance condition is exactly one answer ending in .50.

Run **python dns_trial.py** in this folder. The [test client and responder](dns_trial.py) exchange four DNS requests on an ephemeral loopback UDP port. Compare the [recorded response bytes](dns-results.json) with the [original successful FTP transfer](../../mzansi-metro-connect/evidence/ftp-download.webp).

| Answer | DNS result | Decision for this service |
|---|---|---|
| .40 | NOERROR | Reject the wrong host |
| .40 and .50 | NOERROR | Reject the stale record |
| .50 only | NOERROR | Accept the intended destination |
| Unknown name | NXDOMAIN | Reject the negative control |

These are application payloads from a controlled local test. The PCAP above is generated separately. The responder is a minimal fixture for these exact requests.

For an additional comparison, capture only your own isolated lab adapter, run a lookup for a test name and ping your gateway. Stop the capture and compare the response code and sequence numbers. Keep raw personal traffic out of the repository.
