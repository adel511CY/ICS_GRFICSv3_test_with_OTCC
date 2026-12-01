import struct
import socket
import time
import hashlib
from pathlib import Path

OUT = Path("/home/adel/project/ICS_GRFICSv3_test_with_OTCC/04_Task4_SOC_IDS/Suricata_Rules/Test_PCAPs")
OUT.mkdir(parents=True, exist_ok=True)

def checksum(data):
    if len(data) % 2:
        data += b"\x00"
    total = sum(struct.unpack("!%dH" % (len(data) // 2), data))
    while total >> 16:
        total = (total & 0xffff) + (total >> 16)
    return (~total) & 0xffff

def make_frame(src_ip, dst_ip, src_port, dst_port,
               seq, ack, flags, payload=b"", ident=1):
    src = socket.inet_aton(src_ip)
    dst = socket.inet_aton(dst_ip)

    tcp_len = 20 + len(payload)
    pseudo = struct.pack("!4s4sBBH", src, dst, 0, 6, tcp_len)

    tcp = struct.pack(
        "!HHIIHHHH",
        src_port, dst_port, seq, ack,
        (5 << 12) | flags, 64240, 0, 0
    )
    tcp_sum = checksum(pseudo + tcp + payload)

    tcp = struct.pack(
        "!HHIIHHHH",
        src_port, dst_port, seq, ack,
        (5 << 12) | flags, 64240, tcp_sum, 0
    ) + payload

    total_len = 20 + len(tcp)
    ip = struct.pack(
        "!BBHHHBBH4s4s",
        0x45, 0, total_len, ident, 0x4000,
        64, 6, 0, src, dst
    )
    ip_sum = checksum(ip)
    ip = struct.pack(
        "!BBHHHBBH4s4s",
        0x45, 0, total_len, ident, 0x4000,
        64, 6, ip_sum, src, dst
    )

    client_mac = bytes.fromhex("020000000011")
    server_mac = bytes.fromhex("020000000022")
    return server_mac + client_mac + b"\x08\x00" + ip + tcp

def write_pcap(path, packets):
    with path.open("wb") as f:
        f.write(struct.pack("<IHHIIII", 0xa1b2c3d4, 2, 4, 0, 0, 65535, 1))
        now = int(time.time())
        for i, packet in enumerate(packets):
            f.write(struct.pack("<IIII", now, i * 10000, len(packet), len(packet)))
            f.write(packet)

def build_test(src_ip, src_port, transaction, function_code, pdu):
    length = 1 + len(pdu)
    modbus = struct.pack("!HHHB", transaction, 0, length, 1) + pdu

    frames = [
        make_frame(src_ip, "192.168.95.2", src_port, 502,
                   1000, 0, 0x02, ident=1),
        make_frame("192.168.95.2", src_ip, 502, src_port,
                   5000, 1001, 0x12, ident=2),
        make_frame(src_ip, "192.168.95.2", src_port, 502,
                   1001, 5001, 0x10, ident=3),
        make_frame(src_ip, "192.168.95.2", src_port, 502,
                   1001, 5001, 0x18, modbus, ident=4),
    ]
    return frames, modbus

tests = [
    (
        "T4-02C1_NonHMI_Modbus_Write.pcap",
        "192.168.95.45", 40001, 1, 6,
        struct.pack("!BHH", 6, 1, 2),
        "Non-HMI source 192.168.95.45, Function Code 6"
    ),
    (
        "T4-02C2_HMI_Modbus_FC16_Write.pcap",
        "192.168.90.107", 40002, 2, 16,
        struct.pack("!BHHBHH", 16, 1, 2, 4, 1, 2),
        "HMI source 192.168.90.107, Function Code 16"
    ),
]

for filename, src, port, tx, fc, pdu, description in tests:
    frames, payload = build_test(src, port, tx, fc, pdu)
    path = OUT / filename
    write_pcap(path, frames)

    print("FILE:", path)
    print("TEST:", description)
    print("PACKETS:", len(frames))
    print("MODBUS ADU:", payload.hex(" "))
    print("SIZE:", path.stat().st_size)
    print("SHA256:", hashlib.sha256(path.read_bytes()).hexdigest())
    print()
