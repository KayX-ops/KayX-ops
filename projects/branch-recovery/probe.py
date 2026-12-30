"""Run inside the till namespace. Distinguish DNS from TCP/HTTP failures."""
import http.client
import json
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor

SERVER = '203.0.113.10'
PEER = {'192.0.2.1':'primary', '198.51.100.1':'backup'}

def check(i):
    src = '10.20.0.' + str(i)
    start = time.monotonic()
    stage = 'dns'
    result = dict(path=None)
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.settimeout(.38)
            sock.bind((src, 0))
            sock.connect((SERVER, 53))
            query = bytes.fromhex('341201000001000000000000') + b'\x06orders\x04test\x00\x00\x01\x00\x01'
            sock.send(query)
            reply = sock.recv(512)
            if reply[:2] != query[:2] or reply[3] & 15 or reply[6:8] != b'\x00\x01' or reply[-4:] != socket.inet_aton(SERVER):
                raise ValueError('unexpected DNS answer')
        stage = 'http'
        conn = http.client.HTTPConnection(SERVER, 8080, timeout=.45, source_address=(src,0))
        try:
            conn.request('GET', '/ready', headers={'Host':'orders.test'})
            response = conn.getresponse()
            result['status'] = response.status
            body = json.loads(response.read())
            if response.status != 200 or body.get('service') != 'orders' or body.get('ready') is not True:
                raise ValueError('application unavailable')
            result['path'] = PEER[body['peer']]
            result['stage'] = 'ok'
        finally:
            conn.close()
    except (OSError, ValueError, KeyError, http.client.HTTPException) as err:
        result.update(stage=stage, error=str(err))
    result['ms'] = round(1000*(time.monotonic()-start), 2)
    return result

if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool:
        print(json.dumps(dict(zip(('customer','primary','backup'), pool.map(check,[10,11,12])))))
