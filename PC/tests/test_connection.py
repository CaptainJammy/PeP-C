from src.network.connection import process_message, parse_message, handlers, response_types
from unittest.mock import patch

def test_process_message_ping():
    message = {
        "type": "ping",
        "id": 1,
        "payload": {}
    }
    response = process_message(message)

    assert response.get("type") == "pong", "type != pong"
    assert response.get("id") == 1, "id is incorrect"
    assert response.get("payload") == {}, "payload is incorrect"

def test_process_message_unknown_type():
    message = {
        "type": "banana",
        "id": 1,
        "payload": {}
    }
    response = process_message(message)

    assert response.get("type") == "error", "type != error"
    assert response.get("id") == 1, "id is incorrect"

    payload = response.get("payload")

    assert payload.get("code") == "UNKNOWN_MESSAGE_TYPE"
    assert payload.get("error") is True, "Incorrect error value"
    assert isinstance(payload.get("description"), str), "description is not a string"

def test_process_message_invalid_handler_result():
    original_handler = handlers["ping"]
    try:
        def brokentest(payload):
            return []

        handlers["ping"] = brokentest

        response = process_message({
                                    "type":"ping",
                                    "id": 1,
                                    "payload":{}})
    finally:
        handlers["ping"] = original_handler

    assert response.get("type") == "error"
    assert response.get("id") == 1

    payload = response.get("payload")
    
    assert payload.get("code") == "INTERNAL_ERROR"
    assert payload.get("error") is True, "Incorrect error value"
    assert isinstance(payload.get("description"), str), "description is not a string"

def test_process_message_missing_response_type():
    original_response_type = response_types["ping"]
    try:
        response_types.pop("ping")
        message = {
            "type": "ping",
            "id": 1,
            "payload": {}
        }
        response = process_message(message)
    finally:
        response_types["ping"] = original_response_type

    assert response.get("type") == "error"
    assert response.get("id") == 1

    payload = response.get("payload")

    assert payload.get("code") == "INTERNAL_ERROR"
    assert payload.get("error") is True, "Incorrect error value"
    assert isinstance(payload.get("description"), str), "description is not a string"

def test_process_message_handler_exception():
    original_handler = handlers["ping"]
    try:
        def broken_handler(payload):
            raise RuntimeError("Simulated Handler Failure")
        handlers["ping"] = broken_handler
        message = {
                    "type": "ping",
                    "id": 1,
                    "payload": {}
                }
        response = process_message(message)
    finally:
        handlers["ping"] = original_handler

    assert response.get("type") == "error"
    assert response.get("id") == 1

    payload = response.get("payload")
    
    assert payload.get("code") == "INTERNAL_ERROR"
    assert payload.get("error") is True, "Incorrect error value"
    assert isinstance(payload.get("description"), str), "description is not a string"

def test_parse_message_valid():
    message = '{ "type": "ping", "id": 1, "payload": {} }'

    parsed = parse_message(message)

    assert parsed is not None
    assert parsed ["type"] == "ping"
    assert parsed["id"] == 1
    assert parsed["payload"] == {}

def test_parse_message_invalid_json():
    message = '{ "type": "ping", "id": 1, "payload": {} '

    assert parse_message(message) is None

def test_parse_message_blank_type():
    message = '{ "type": "         ", "id": 1, "payload": {} }'

    assert parse_message(message) is None

def test_parse_message_boolean_id():
    message = '{ "type": "ping", "id": true, "payload": {} }'

    assert parse_message(message) is None

def test_parse_message_invalid_payload():
    message = '{ "type": "ping", "id": 1, "payload": [] }'

    assert parse_message(message) is None

def test_parse_message_non_dictionary():
    assert parse_message('["ping"]') is None
    assert parse_message('null') is None
    assert parse_message('123') is None
    assert parse_message('"ping"') is None

def test_parse_message_invalid_id():
    assert parse_message('{ "type": "ping", "id": 0, "payload": {} }') is None
    assert parse_message('{ "type": "ping", "id": -1, "payload": {} }') is None
    assert parse_message('{ "type": "ping", "id": "1", "payload": {} }') is None

def test_parse_message_invalid_type():
    assert parse_message('{ "id": 1, "payload": {} }') is None
    assert parse_message('{ "type": 123, "id": 1, "payload": {} }') is None
    
def test_process_message_get_cpu():
    response = process_message({
        "type": "get_cpu",
        "id": 2,
        "payload": {}
    })

    assert response.get("type") == "cpu"
    assert response.get("id") == 2

    payload = response.get("payload")

    assert isinstance(payload.get("usage"), (int, float))
    assert 0 <= payload.get("usage") <= 100

def test_process_message_get_cpu_exception():
    with patch("src.network.connection.get_cpu_usage", side_effect=RuntimeError("CPU unavailable")):
        response = process_message({
            "type": "get_cpu",
            "id": 2,
            "payload": {}
        })

        assert response.get("type") == "error"
        assert response.get("id") == 2

        payload = response.get("payload")

        assert payload.get("code") == "INTERNAL_ERROR"
        assert payload.get("error") is True
        assert isinstance(payload.get("description"), str)

@patch("src.network.connection.media.get_mute_state", return_value=False)
def test_process_message_get_media_state(mock_mute):
    message = {
        "type": "get_media_state",
        "id": 1,
        "payload": {}
    }

    with patch("src.network.connection.media.media_state", "Playing"):
        response = process_message(message)

    assert response.get("type") == "media_state"
    assert response.get("id") == 1
    assert response.get("payload") == {
        "playback": "Playing",
        "muted": False
    }