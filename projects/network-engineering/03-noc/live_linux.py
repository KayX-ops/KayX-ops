"""Controlled UDP service probes and Linux byte counters. Only uses loopback."""
import argparse
import socket
import time
from pathlib import Path
from threading import Thread, Event
from statistics import mean


def rx_bytes():
    for line in Path('/proc/net/dev').read_text().splitlines():
        if line.strip().startswith('lo:'):
            return int(line.split(':')[1].split()[0])
    raise RuntimeError('Linux loopback counters unavailable')


def serve(sock, done):
    sock.settimeout(.1)
    while not done.is_set():
        try:
            data = sock.recv(2048)
        except socket.timeout:
            continue
        if data == b'stop':
            return
        # Controlled impairment on the lab responder. No host firewall changes.
        if data.startswith(b'drop'):
            continue
        sock.send(data)


def pair():
    a, b = [socket.socket(socket.AF_INET, socket.SOCK_DGRAM) for _ in range(2)]
    for s in (a,b):
        s.bind(('127.0.0.1',0))
    a.connect(b.getsockname())
    b.connect(a.getsockname())
    return a,b


def main(cycles):
    client, agent = pair()
    logger, collector = pair()
    done = Event()
    thread = Thread(target=serve, args=(agent, done), daemon=True)
    thread.start()
    client.settimeout(.075)
    collector.settimeout(1)
    began = time.monotonic()
    down, incidents, durations = None, [], []
    previous = rx_bytes()
    last = began
    with client, agent, logger, collector:
        try:
            print('window,elapsed_s,sent,received,loss_pct,mean_rtt_ms,lo_rx_bps,events')
            for i in range(cycles):
                tick = time.monotonic()
                times = []
                for j in range(5):
                    impaired = i in (3,4,7) or (i == 2 and j == 1)
                    data = (b'drop' if impaired else b'echo') + f'{i}-{j}'.encode().ljust(512,b'.')
                    start = time.monotonic()
                    client.send(data)
                    try:
                        if client.recv(2048) == data:
                            times.append((time.monotonic()-start)*1000)
                    except socket.timeout:
                        pass
                time.sleep(max(0, tick+1-time.monotonic()))
                current, now = rx_bytes(), time.monotonic()
                rate = round((current-previous)*8/(now-last))
                previous,last = current,now
                events = []
                if not times and down is None:
                    down = now
                    incidents.append(now)
                    events.append('DOWN')
                    if len(incidents)>1 and now-incidents[-2]<=600:
                        events.append('ESCALATE')
                elif times and down is not None:
                    durations.append(now-down)
                    down = None
                    events.append('RESTORED')
                elif 0<len(times)<5:
                    events.append('LOSS')
                received = []
                for event in events:
                    logger.send(f'<164>1 - pta-loop probe - LAB - {i} {event}'.encode())
                    received.append(collector.recv(512).decode().split()[-1])
                if received != events:
                    raise RuntimeError('Local event delivery failed')
                rtt = round(mean(times),3) if times else ''
                print(f'{i},{now-began:.3f},5,{len(times)},{100-20*len(times)},{rtt},{rate},{" ".join(received)}',flush=True)
        finally:
            done.set()
            client.send(b'stop')
            thread.join(timeout=1)
    if len(durations)!=2:
        raise RuntimeError('Unexpected number of completed outages')
    import sys
    print(f'Mean detected recovery {mean(durations):.3f} s over two incidents',file=sys.stderr)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cycles',type=int,default=10)
    args = parser.parse_args()
    if args.cycles < 10:
        parser.error('use at least 10 windows')
    main(args.cycles)
