# Pretoria branch recovery

> **Change** · The till lost HTTP access while router pings passed. The controller tested DNS and HTTP before switching WANs.  
> **Result** · The till received HTTP 200 after 3.869 seconds in the recorded Linux run.

**Michael Kopano Matthews · Network engineering lab · AI-assisted implementation**

A router can still ping a provider while the till behind it cannot place an order. How can a branch restore service without sending every connection down an untested backup line?

This lab answers that question for one simulated branch and one read-only application. It creates real Linux network namespaces, routes, firewall rules, DNS requests and HTTP connections. There are no live orders, card details or connections to a business network.

[Run the exercise on GitHub](https://github.com/KayX-ops/KayX-ops/actions/workflows/branch-recovery.yml) · [Scenario walkthrough](WALKTHROUGH.md)

## What happened on 30 December 2026

[Successful Ubuntu run](https://github.com/KayX-ops/KayX-ops/actions/runs/52651812378) · [Measured results](evidence/summary.json) · [Event timeline](evidence/events.jsonl) · [HTTP access log](evidence/http.log)

| Injected fault | Detected | Verified service | Decision |
|---|---:|---:|---|
| Primary HTTP blocked while router ping passed | 1.696 s | 3.869 s | Switched |
| Primary DNS blocked | 1.538 s | 3.497 s | Switched |
| Application blocked on both paths | 1.680 s | 2.472 s | Logged escalation, stayed put |
| Primary PAT bypassed while router ping passed | 1.544 s | 3.514 s | Switched |
| Primary interface down | 1.541 s | 3.506 s | Switched |

Both times start at fault injection. The shared service was restored by the test harness removing the block. The controller did not repair it. Each of the four path changes was followed by a verified return to primary. These timings are a single run with accelerated probes. The interactive watch mode samples more slowly.

**The useful finding.** A router-originated ping does not test translation of a customer packet. When primary PAT was disabled, even the till's DNS request failed. Working DNS and HTTP on the backup proved a better path existed. The controller switched the till, then verified new requests. Root cause in this test is known from the injection. Automatically inferring PAT from a DNS timeout would be unsafe.

The archived files are the extracted branch-evidence artifact for commit [17e6f0c](https://github.com/KayX-ops/KayX-ops/commit/17e6f0c2448381f3d1daab1170294d3fc02561f2). GitHub's archive SHA-256 was `f165d208a46b8e4943f93920baf6ab274e4d94cc2e3dd8a62c0db21d714efb30`. The DNS server intentionally has no upstream resolver. BIRD recorded netlink errors during the interface outage. The test checked the primary route again before exit.

## What runs

```mermaid
flowchart LR
 T["Till · 10.20.0.10"] --> E["Branch router"]
 E -->|Primary · 192.0.2.0/30| P["Provider"]
 E -->|Backup · 198.51.100.0/30| P
 P --> A["orders.test · 203.0.113.10"]
 C["Controller"] -. verifies from .10, .11, .12 .-> T
 C -. changes table 110 .-> E
```

The till has two extra source IPs for testing paths independently. The router pins .11 to the primary and .12 to the backup. An unreachable rule after each lookup prevents a failed probe silently using another route. Both paths use masquerade. A provider response identifies the translated peer, so an HTTP 200 on the wrong path fails verification.

BIRD runs OSPF on the primary and a less preferred static route in the ordinary table. Service-specific policy routing takes precedence. The Python controller changes only table 110 for the till's requests to the service IP. OSPF alone cannot detect a missing translation or failed application. No host routes are changed.

1. Probe all three sources concurrently. Validate a fixed DNS A record, then open a fresh HTTP connection and check status, JSON and observed source.
2. Require two failed customer samples, a failing active probe and two healthy alternate samples. If there is no proven improvement, log an escalation.
3. Replace one route and immediately test the customer path. If verification fails, restore the previous route and wait ten sampling intervals before retrying.
4. Close an incident after two further healthy customer checks. Prefer primary again after five consecutive successful primary checks once the incident is closed.

## Operating the lab

**GitHub Actions.** The repository owner can open the workflow, select **Run workflow** on main and read the job summary. The branch-evidence download is retained for 14 days. Each job creates and removes its own infrastructure. The workflow also runs on lab code changes.

**Local Ubuntu 24.04 VM.** Use a disposable VM with sudo, working Linux network namespaces, and no real customer traffic. Review the scripts before running as root. In this directory run

```bash
sudo apt-get update
sudo apt-get install -y bird2 dnsmasq-base nftables iproute2 iputils-ping python3
python3 -m unittest -v
sudo bash lab.sh
```

For a live demonstration run `sudo bash lab.sh --watch`. Leave it open in one terminal and follow the walkthrough in another. Ctrl+C stops the processes and removes the namespaces. The watch loop samples indefinitely, so monitor disk use. Do not use this script as a production daemon.

## Boundaries

- One till and a single simulated provider with two paths. There is no independent carrier, real payment processor, production SLA or measured business saving.
- The service uses plain HTTP inside isolated namespaces. It checks reachability and response content, not transaction completion, existing TCP session continuity or TLS.
- A failed DNS stage shows where a request stopped. The PAT fault also breaks DNS. A stage alone cannot prove a root cause.
- Escalations are local structured log events. No SMS, external ticket, Zabbix integration, persistent monitoring server, VPN or automatic changes to a physical router are included.
- Before a real pilot, validate separate circuits and service allowlists, authenticated probes, backup capacity, rollback, monitoring ownership, alert delivery, data retention and change approval with the network owner.
