import importlib
import json

def load_module():
    """
    Import (or reload) the Lambda after Moto has created the mocked AWS
    resources. This ensures the module's global DynamoDB objects point at
    Moto instead of real AWS.
    """
    # DO NOT IMPORT THE FUNCTION UP TOP, IMPORT IT IN THIS FUNCTION
    module = importlib.import_module("lambdas.device_api.devices.devices_put")
    return importlib.reload(module)

def test_upload_firmware_only(monkeypatch):
    module = load_module()

    monkeypatch.setattr(module, "is_device_blocked", lambda **kwargs: False)
    monkeypatch.setattr(module, "is_device_archived", lambda **kwargs: False)

    monkeypatch.setattr(
        module.device_table,
        "query",
        lambda **kwargs: {"Items": [{"id": 1}]}
    )

    updated = {}

    def fake_update_item(**kwargs):
        updated.update(kwargs)

    monkeypatch.setattr(module.device_table, "update_item", fake_update_item)

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.2.3"
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=Device1"
                }
            }
        }
    }

    response = module.upload_device_data(event, None)

    assert response["statusCode"] == 200

    body = json.loads(response["body"])
    assert body["message"] == "Firmware version updated successfully"

    assert updated["Key"] == {"id": 1}

def test_upload_data_only(monkeypatch):
    module = load_module()

    monkeypatch.setattr(module, "is_device_blocked", lambda **kwargs: False)
    monkeypatch.setattr(module, "is_device_archived", lambda **kwargs: False)

    monkeypatch.setattr(
        module.device_table,
        "query",
        lambda **kwargs: {"Items": [{"id": 1}]}
    )

    monkeypatch.setattr(module, "get_device_trail_id", lambda *args: (10, 20))

    monkeypatch.setattr(
        module,
        "upload_trail_data",
        lambda event, context: {
            "statusCode": 200,
            "body": json.dumps({"message": "Trail data uploaded"})
        },
    )

    event = {
        "body": {
            "name": "Device1",
            "battery": 95,
            "data": [{"ts": 12345, "count": 2}]
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=Device1"
                }
            }
        }
    }

    response = module.upload_device_data(event, None)

    assert response["statusCode"] == 200
    assert json.loads(response["body"])["message"] == "Device data uploaded successfully"

def test_upload_firmware_and_device(monkeypatch):
    module = load_module()

    monkeypatch.setattr(module, "is_device_blocked", lambda **kwargs: False)
    monkeypatch.setattr(module, "is_device_archived", lambda **kwargs: False)

    monkeypatch.setattr(
        module.device_table,
        "query",
        lambda **kwargs: {"Items": [{"id": 1}]}
    )

    monkeypatch.setattr(module, "get_device_trail_id", lambda *args: (10, 20))

    monkeypatch.setattr(
        module,
        "upload_trail_data",
        lambda event, context: {
            "statusCode": 200,
            "body": json.dumps({"message": "Trail data uploaded"})
        },
    )

    event = {
        "body": {
            "name": "Device1",
            "battery": 95,
            "data": [{"ts": 12345, "count": 2}],
            "firmware_version": "1.2.3"
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=Device1"
                }
            }
        }
    }

    response = module.upload_device_data(event, None)

    body = json.loads(response["body"])

    assert body["message"] == (
        "Firmware version updated successfully, "
        "Device data uploaded successfully"
    )

def test_empty_body():
    module = load_module()

    response = module.upload_device_data({"body": {}}, None)

    assert response["statusCode"] == 400

    body = json.loads(response["body"])
    assert "Request body cannot be empty" in body["error"]

def test_missing_name():
    module = load_module()

    event = {
    "body": {
        "firmware_version": "1.0"
    }
}
    
    response = module.upload_device_data(event, None)
    
    assert response["statusCode"] == 400

def test_missing_certificate():
    module = load_module()

    event = {
    "body": {
        "name": "Device1",
        "firmware_version": "1.0"
    }
}
    
    response = module.upload_device_data(event, None)

    body = json.loads(response["body"])
    assert response["statusCode"] == 400
    assert "No client certificate" in body["error"]

def test_certificate_mismatch():

    module = load_module()

    event = {
            "body": {
                "name": "Device1",
                "battery": 95,
                "data": [{"ts": 12345, "count": 2}],
                "firmware_version": "1.2.3"
            },
            "requestContext": {
                "identity": {
                    "clientCert": {
                        "subjectDN": "CN=WrongDevice"
                    }
                }
            }
        }

    response = module.upload_device_data(event, None)

    assert response["statusCode"] == 400

def test_blocked_device(monkeypatch):
    module = load_module()

    monkeypatch.setattr(module, "is_device_blocked", lambda **kwargs: True)

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.2.3"
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=Device1"
                }
            }
        }
    }

    response = module.upload_device_data(event, None)

    assert response["statusCode"] == 403

    body = json.loads(response["body"])
    assert body["error"] == "Device is blocked. Data upload rejected."

def test_archived_device(monkeypatch):
    module = load_module()

    monkeypatch.setattr(module, "is_device_blocked", lambda **kwargs: False)
    monkeypatch.setattr(module, "is_device_archived", lambda **kwargs: True)

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.2.3"
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=Device1"
                }
            }
        }
    }

    response = module.upload_device_data(event, None)

    assert response["statusCode"] == 403

    body = json.loads(response["body"])
    assert body["error"] == "Device is archived. Data upload rejected."

def test_device_not_registered(monkeypatch):
    module = load_module()

    monkeypatch.setattr(module, "is_device_blocked", lambda **kwargs: False)
    monkeypatch.setattr(module, "is_device_archived", lambda **kwargs: False)

    monkeypatch.setattr(
        module.device_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.2.3"
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=Device1"
                }
            }
        }
    }

    response = module.upload_device_data(event, None)

    assert response["statusCode"] == 400

    body = json.loads(response["body"])
    assert "Cannot find device with name [Device1]" in body["error"]