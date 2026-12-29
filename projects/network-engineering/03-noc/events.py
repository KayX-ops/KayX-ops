"""Replay the CSV log column across a local UDP socket and correlate with probes."""
import csv
import socket
from watch import ROOT, analyse


def correlate():
    with (ROOT / 'link.csv').open() as f:
        rows = list(csv.reader(f))[1:]
    report = analyse(rows)
    down = [t for t, code, _ in report['alerts'] if code == 'DOWN']
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as rx, \
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as tx:
        rx.bind(('127.0.0.1', 0))
        rx.settimeout(2)
        tx.connect(rx.getsockname())
        rx.connect(tx.getsockname())
        for row in rows:
            if not row[-1]:
                continue
            t = int(row[0])
            msg = f'<165>1 - pta-edge link - LAB - {t} {row[-1]}'
            tx.send(msg.encode('ascii'))
            fields = rx.recv(2048).decode('ascii').split(' ', 8)
            tick, note = int(fields[7]), fields[8]
            print(f'+{tick:03d}s  {note}')
            if tick in down and note.endswith('down'):
                recent = [d for d in down if tick-600 <= d <= tick]
                if len(recent) == 2:
                    print('ESCALATE  Two down transitions in ten minutes. Request peer counters.')


if __name__ == '__main__':
    correlate()
