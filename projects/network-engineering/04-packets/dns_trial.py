"""Exchange DNS messages with a tiny single-record responder over IPv4 loopback."""
import json
import socket
import struct
from pathlib import Path

HEADER = struct.Struct("!6H")
NAME = "ftp.mzansi.test"
HOST = "127.0.0.1"


def question(name):
    return b''.join(bytes([len(label)]) + label.encode('ascii')
                    for label in name.split('.')) + b'\0\0\1\0\1'


def answer(message, records):
    ident, flags, count, _, _, _ = HEADER.unpack_from(message)
    if count != 1 or flags != 256:
        raise ValueError('Expected one standard lab question')
    query = message[12:]
    matches = records if query == question(NAME) else []
    header = HEADER.pack(ident, 0x8400 if matches else 0x8403, 1, len(matches), 0, 0)
    return header + query + b''.join(
        struct.pack('!HHHIH4s', 0xc00c, 1, 1, 60, 4, socket.inet_aton(ip))
        for ip in matches)


def trial():
    results = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server, \
            socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
        server.bind((HOST, 0))
        client.connect(server.getsockname())
        client.settimeout(2)
        server.settimeout(2)
        wrong, right = '10.10.100.40', '10.10.100.50'
        for ident, (name, records) in enumerate([
            (NAME, [wrong]), (NAME, [wrong, right]), (NAME, [right]),
            ('missing.mzansi.test', [right])
        ], 1):
            client.send(HEADER.pack(ident, 256, 1, 0, 0, 0) + question(name))
            request, addr = server.recvfrom(512)
            server.sendto(answer(request, records), addr)
            response = client.recv(512)
            txid, flags, _, num, _, _ = HEADER.unpack_from(response)
            if txid != ident or not flags & 0x8000 or response[12:len(request)] != request[12:]:
                raise ValueError('Response does not match request')
            addresses = [socket.inet_ntoa(response[len(request)+16*i+12:len(request)+16*i+16])
                         for i in range(num)]
            results.append(dict(name=name, rcode=flags & 15, addresses=addresses,
                                accepted=addresses == [right] and flags & 15 == 0,
                                request_hex=request.hex(), response_hex=response.hex()))
    return results


if __name__ == '__main__':
    events = trial()
    if [e['accepted'] for e in events] != [False, False, True, False] or events[-1]['rcode'] != 3:
        raise RuntimeError('DNS exercise failed')
    print(json.dumps(events, indent=2))
