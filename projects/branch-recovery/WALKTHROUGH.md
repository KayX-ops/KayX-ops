# Branch outage drill

**Kopano Michael Matthews · Pretoria · Independent practice**

## Demonstrate it

Start the watch loop described in the README. Copy the lab identifier printed at startup, for example pta-1234. In a second shell substitute the actual identifier in the first line. These commands target only the disposable lab.

```bash
LAB=pta-1234
sudo ip netns list
sudo ip netns exec "$LAB-edge" ip rule show
sudo ip netns exec "$LAB-edge" ip route show table 110
sudo ip netns exec "$LAB-till" python3 probe.py
```

**Challenge 1.** Predict which source address a customer request should present to the provider, then block only the primary service port.

```bash
sudo ip netns exec "$LAB-provider" nft add rule ip faults input iifname uplink tcp dport 8080 drop
sudo ip netns exec "$LAB-edge" ping -c 2 203.0.113.10
sudo ip netns exec "$LAB-till" python3 probe.py
```

Observe the attempt and resolution in the first terminal. Check the route again. The router ping still works. The primary probe fails HTTP. New till connections should arrive from 198.51.100.1. Remove the test fault.

```bash
sudo ip netns exec "$LAB-provider" nft flush chain ip faults input
```

Wait for failback and check that the till uses 192.0.2.1 again. Explain why an immediate switch on a single good probe could cause flapping.

**Challenge 2.** Start again with both paths healthy. Block the service on both links.

```bash
sudo ip netns exec "$LAB-provider" nft add rule ip faults input tcp dport 8080 drop
```

Predict what should happen to table 110. A single escalation should appear. Restore the test service with the same flush command. Verify two healthy customer samples before closure. Press Ctrl+C in the first terminal.

## Read a completed run

Open the latest run directory. The first failure timestamp is recorded immediately after fault injection. Detection is measured at the second failed sample. Verified recovery runs from injection to confirmation of two healthy customer checks, including the wait for fault removal in the shared-outage case. The switch count excludes planned failback. These are per-run timings, not long-term averages.

| Evidence | Interview question |
|---|---|
| ospf.txt | Which neighbour reached FULL? |
| rules.txt | How can the policy route differ from the router's own route? |
| firewall.txt | Which interfaces translate the client source address? |
| http.log | Which IP actually reached the provider after failover? |
| events.jsonl | How did the application failure differ from the DNS failure? |
| summary.json | How long did each case take and did the controller switch? |

In a completed automated run, extract the decision timeline from the lab directory.

```bash
python3 - <<'PY'
import pathlib, json
run = max(pathlib.Path('.').glob('run-*'), key=lambda p:p.stat().st_mtime)
for line in (run/'events.jsonl').read_text().splitlines():
    row=json.loads(line)
    if row['event']!='sample':
        print(row['t'], row['event'], row.get('kind') or row.get('active',''))
PY
```

## Hand over an incident

Record the affected service, customer symptoms, independent path evidence, change made, outcome, time to detect, time to verify, and what remains uncertain. Explain why a successful ping from the router is insufficient. Repeat without these commands once you can identify the correct namespaces independently.
