import importlib
import json


def load_module():
    module = importlib.import_module("lambdas.public_api.device_metadata.device_metadata_get")
    return importlib.reload(module)


def test_get_all_devices(monkeypatch):
    module = load_module()

    monkeypatch.setattr(
        module.device_table,
        "scan",
        lambda: {
            "Items": [
                {
                    "id": 1,
                    "name": "Device1"
                }
            ]
        }
    )

    monkeypatch.setattr(
        module.device_trail_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(
        module.registration_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(
        module.device_log_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(module, "convert_decimals", lambda x: x)

    response = module.get_device_metadata({}, None)

    assert response["statusCode"] == 200

    body = json.loads(response["body"])

    assert len(body) == 1
    assert body[0]["id"] == 1
    assert body[0]["name"] == "Device1"

def test_get_specific_devices(monkeypatch):
    module = load_module()

    monkeypatch.setattr(
        module.dynamodb,
        "batch_get_item",
        lambda **kwargs: {
            "Responses": {
                module.device_table.name: [
                    {
                        "id": 1,
                        "name": "Device1"
                    }
                ]
            }
        }
    )

    monkeypatch.setattr(
        module.device_trail_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(
        module.registration_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(
        module.device_log_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(module, "convert_decimals", lambda x: x)

    event = {
        "multiValueQueryStringParameters": {
            "device_id": ["1"]
        }
    }

    response = module.get_device_metadata(event, None)

    assert response["statusCode"] == 200

    body = json.loads(response["body"])

    assert body[0]["id"] == 1

def test_invalid_device_id():
    module = load_module()

    event = {
        "multiValueQueryStringParameters": {
            "device_id": ["abc"]
        }
    }

    response = module.get_device_metadata(event, None)

    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert body["error"] == "Invalid device_id_list format"

def test_trail_history(monkeypatch):
    module = load_module()

    monkeypatch.setattr(
        module.device_table,
        "scan",
        lambda: {
            "Items": [
                {
                    "id": 1,
                    "name": "Device1"
                }
            ]
        }
    )

    monkeypatch.setattr(
        module.device_trail_table,
        "query",
        lambda **kwargs: {
            "Items": [
                {
                    "trail_id": 10,
                    "notes": "Installed",
                    "date_installed": 100,
                }
            ]
        }
    )

    monkeypatch.setattr(
        module.registration_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(
        module.device_log_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(module, "convert_decimals", lambda x: x)

    response = module.get_device_metadata({}, None)

    body = json.loads(response["body"])

    assert body[0]["current_trail_id"] == 10
    assert len(body[0]["trail_history"]) == 1

def test_registration_info(monkeypatch):
    module = load_module()

    monkeypatch.setattr(
        module.device_table,
        "scan",
        lambda: {"Items": [{"id": 1}]}
    )

    monkeypatch.setattr(
        module.device_trail_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(
        module.registration_table,
        "query",
        lambda **kwargs: {
            "Items": [
                {
                    "registration_id": 5,
                    "date_registered": 123
                }
            ]
        }
    )

    monkeypatch.setattr(
        module.device_log_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(module, "convert_decimals", lambda x: x)

    response = module.get_device_metadata({}, None)

    body = json.loads(response["body"])

    assert body[0]["registration_id"] == 5
    assert body[0]["date_registered"] == 123

def test_device_log(monkeypatch):
    module = load_module()

    monkeypatch.setattr(
        module.device_table,
        "scan",
        lambda: {"Items": [{"id": 1}]}
    )

    monkeypatch.setattr(
        module.device_trail_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(
        module.registration_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(
        module.device_log_table,
        "query",
        lambda **kwargs: {
            "Items": [
                {
                    "battery": 91,
                    "time": 123456
                }
            ]
        }
    )

    monkeypatch.setattr(module, "convert_decimals", lambda x: x)

    response = module.get_device_metadata({}, None)

    body = json.loads(response["body"])

    assert body[0]["battery"] == 91
    assert body[0]["last_updated"] == 123456

def test_empty_database(monkeypatch):
    module = load_module()

    monkeypatch.setattr(
        module.device_table,
        "scan",
        lambda: {"Items": []}
    )

    monkeypatch.setattr(module, "convert_decimals", lambda x: x)

    response = module.get_device_metadata({}, None)

    assert response["statusCode"] == 200

    body = json.loads(response["body"])

    assert body == []

def test_scan_exception(monkeypatch):
    module = load_module()

    def boom():
        raise RuntimeError("boom")

    monkeypatch.setattr(module.device_table, "scan", boom)

    response = module.get_device_metadata({}, None)

    assert response["statusCode"] == 500

    body = json.loads(response["body"])

    assert "Internal server error" in body["error"]