import importlib
import json

def load_module():
    """
    Import (or reload) the Lambda after Moto has created the mocked AWS
    resources. This ensures the module's global DynamoDB objects point at
    Moto instead of real AWS.
    """
    # DO NOT IMPORT THE FUNCTION UP TOP, IMPORT IT IN THIS FUNCTION
    module = importlib.import_module("lambdas.device_api.devices.devices_post")
    return importlib.reload(module)

def test_empty_body():
    #Arrange
    module = load_module()

    event = {
        "body": {
        }
    }

    #Act
    response = module.upload_device_info(event, None)
    
    #Assert
    assert response["statusCode"] == 400
    
    body = json.loads(response["body"])
    assert body["error"] == "Invalid data format: Request body cannot be empty"

def test_missing_name():
    module = load_module()

    event = {
        "body": {
            "firmware_version": "1.0",
            "date_manufactured": "2026-01-01T00:00:00"
        }
    }

    response = module.upload_device_info(event, None)

    assert response["statusCode"] == 400

    body = json.loads(response["body"])
    assert body["error"] == "Invalid data format: Missing required field: name"

def test_missing_firmware():
    module = load_module()

    event = {
        "body": {
            "name": "Device1",
            "date_manufactured": "2026-01-01T00:00:00"
        }
    }

    response = module.upload_device_info(event, None)

    assert response["statusCode"] == 400

    body = json.loads(response["body"])
    assert body["error"] == "Invalid data format: Missing required field: firmware_version"

def test_missing_date_manufactured():
    module = load_module()

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.0",
        }
    }

    response = module.upload_device_info(event, None)

    assert response["statusCode"] == 400

    body = json.loads(response["body"])
    assert body["error"] == "Invalid data format: Missing required field: date_manufactured"

def test_missing_certificate():
    module = load_module()

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.0",
            "date_manufactured": "2026-01-01T00:00:00"
        }
    }

    response = module.upload_device_info(event, None)

    assert response["statusCode"] == 400

def test_certificate_name_mismatch():
    module = load_module()

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.0",
            "date_manufactured": "2026-01-01T00:00:00"
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=AnotherDevice"
                }
            }
        }
    }

    response = module.upload_device_info(event, None)

    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert body["error"] == "Invalid data format: Device certificate information does not match the requested device for data test"

def test_blocked_device(monkeypatch):
    module = load_module()

    monkeypatch.setattr(module, "is_device_blocked", lambda **kwargs: True)

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.0",
            "date_manufactured": "2026-01-01T00:00:00"
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=Device1"
                }
            }
        }
    }

    response = module.upload_device_info(event, None)

    assert response["statusCode"] == 403

def test_archived_device(monkeypatch):
    module = load_module()
    monkeypatch.setattr(module, "is_device_blocked", lambda **kwargs: False)
    monkeypatch.setattr(module, "is_device_archived", lambda **kwargs: True)

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.0",
            "date_manufactured": "2026-01-01T00:00:00"
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=Device1"
                }
            }
        }
    }

    response = module.upload_device_info(event, None)

    assert response["statusCode"] == 403

def test_device_not_found(monkeypatch):
    module = load_module()

    monkeypatch.setattr(
        module.device_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.0",
            "date_manufactured": "2026-01-01T00:00:00"
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=Device1"
                }
            }
        }
    }

    response = module.upload_device_info(event, None)

    assert response["statusCode"] == 400

def test_invalid_date():
    module = load_module()

    event = {
        "body": {
            "name": "Device1",
            "firmware_version": "1.0",
            "date_manufactured": "test"
        },
        "requestContext": {
            "identity": {
                "clientCert": {
                    "subjectDN": "CN=Device1"
                }
            }
        }
    }

    response = module.upload_device_info(event, None)

    assert response["statusCode"] == 400