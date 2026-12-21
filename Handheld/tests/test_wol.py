import socket
from src.network.wol import create_magic_packet, send_magic_packet
from unittest.mock import patch, MagicMock

def test_create_magic_packet():
    packet = create_magic_packet("AA:BB:CC:DD:EE:FF")

    assert len(packet)==102
    assert packet[:6].hex() == "ffffffffffff"
    assert packet[6:] == bytes.fromhex("AABBCCDDEEFF") * 16

@patch("src.network.wol.socket.socket")
def test_send_magic_packet(mock_socket):
    mock_sock = MagicMock()
    mock_socket.return_value.__enter__.return_value = mock_sock

    send_magic_packet("AA:BB:CC:DD:EE:FF")

    mock_socket.assert_called_once_with(socket.AF_INET, socket.SOCK_DGRAM)

    mock_sock.setsockopt.assert_called_once_with(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    mock_sock.sendto.assert_called_once_with(create_magic_packet("AA:BB:CC:DD:EE:FF"), ("255.255.255.255", 9))