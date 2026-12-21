import socket

def create_magic_packet(mac_address):
    mac_bytes = bytes.fromhex(mac_address.replace(":", ""))

    return b"\xff" * 6 + mac_bytes * 16

def send_magic_packet(mac_address):
    packet = create_magic_packet(mac_address)

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        sock.sendto(packet, ("255.255.255.255", 9))