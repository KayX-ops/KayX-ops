# Packet investigation · A working gateway and a failed lookup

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

For a real comparison, capture only your own isolated lab adapter, run a lookup for a test name and ping your gateway. Stop the capture and compare the response code and sequence numbers. Keep raw personal traffic out of the repository.
