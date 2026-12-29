"""Create a deterministic training capture. No traffic is transmitted."""
from struct import pack, unpack
from socket import inet_aton as ip
from pathlib import Path

client, gateway = ip("192.0.2.25"), ip("192.0.2.1")
a, b = bytes.fromhex("020000000025"), bytes.fromhex("020000000001")
broadcast = b'\xff'*6
frames = []


def checksum(data):
    data += bytes(len(data)%2)
    n = sum(unpack("!%dH" % (len(data)//2), data))
    while n >> 16:
        n = (n & 65535) + (n >> 16)
    return 65535-n


def frame(src, dst, kind, payload):
    frames.append((dst+src+pack("!H", kind)+payload).ljust(60,b'\0'))


def send(proto, body, reply=False, dhcp=False):
    src,dst = (gateway,client) if reply else (client,gateway)
    if dhcp:
        src,dst = (gateway if reply else bytes(4)), bytes([255])*4
    header = pack("!BBHHHBBH4s4s",69,0,20+len(body),len(frames)+1,0,64,proto,0,src,dst)
    header = header[:10]+pack("!H",checksum(header))+header[12:]
    frame(b if reply else a, broadcast if dhcp else (a if reply else b),2048,header+body)


def udp(s,d,data,reply=False,dhcp=False):
    send(17,pack("!HHHH",s,d,len(data)+8,0)+data,reply,dhcp)


for kind in (1,2,3,5):
    reply = kind in (2,5)
    boot = pack("!BBBBIHH",1+reply,1,6,0,123456,0,32768)+bytes(4)
    boot += (client if reply else bytes(4))+bytes(8)+a+bytes(202)
    opts = bytes.fromhex("638253633501")+bytes([kind])
    if reply or kind==3:
        opts += bytes([54,4])+gateway
    if reply:
        opts += bytes([51,4])+pack("!I",3600)+bytes([1,4,255,255,255,0,3,4])+gateway
    if kind==3:
        opts += bytes([50,4])+client
    udp(67 if reply else 68,68 if reply else 67,(boot+opts+b'\xff').ljust(300,b'\0'),reply,True)

for reply in (False,True):
    arp = pack("!HHBBH",1,2048,6,4,1+reply)
    arp += b+gateway+a+client if reply else a+client+bytes(6)+gateway
    frame(b if reply else a,a if reply else broadcast,2054,arp)

for seq,kind in [(1,8),(1,0),(2,8),(3,8),(3,0)]:
    msg = pack("!BBHHH",kind,0,0,40,seq)+b'Pretoria'
    send(1,msg[:2]+pack("!H",checksum(msg))+msg[4:],kind==0)

for reply in (False,True):
    dns = pack("!6H",99,0x8183 if reply else 256,1,0,0,0)
    dns += b'\x05payrl\x04test\0\0\1\0\1'
    udp(53 if reply else 50001,50001 if reply else 53,dns,reply)


def tcp(seq,ack,flags,reply=False,data=b''):
    src,dst,s,d = (gateway,client,8080,50000) if reply else (client,gateway,50000,8080)
    segment = pack("!HHIIBBHHH",s,d,seq,ack,80,flags,8192,0,0)+data
    ck = checksum(src+dst+pack("!HH",6,len(segment))+segment)
    send(6,segment[:16]+pack("!H",ck)+segment[18:],reply)


tcp(100,0,2)
tcp(900,101,18,True)
tcp(101,901,16)
for _ in range(2):
    tcp(101,901,24,data=b"status\r\n")
tcp(901,109,16,True)
with Path(__file__).with_name('pretoria.pcap').open('wb') as f:
    f.write(pack('<IHHIIII',0xa1b2c3d4,2,4,0,0,65535,1))
    for i,data in enumerate(frames):
        f.write(pack('<IIII',1700000000+i,0,len(data),len(data))+data)
