import importlib
import json

from test_data import DEVICE_LOG_DATA

def load_module():
    """
    Import (or reload) the Lambda after Moto has created the mocked AWS
    resources. This ensures the module"s global DynamoDB objects point at
    Moto instead of real AWS.
    """
    # DO NOT IMPORT THE FUNCTION UP TOP, IMPORT IT IN THIS FUNCTION
    module = importlib.import_module("lambdas.public_api.device_management.device_management_get")
    return importlib.reload(module)


def test_get_device_logs():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "limit": "7"
        },
        "multiValueQueryStringParameters": {
            "device_id": list({str(log["device_id"]) for log in DEVICE_LOG_DATA})
        },
    }

    # Act
    response = module.get_device_management(event, None)

    # Assert
    assert response != None
    assert response.get("statusCode") == 200

    logs = json.loads(response["body"])
    assert logs != None

    for device_id in {log["device_id"] for log in DEVICE_LOG_DATA}:
        expected_device_logs = [log for log in DEVICE_LOG_DATA if log["device_id"] == device_id][-7:]
        expected_device_logs.reverse()
        actual_device_logs = [log for log in logs if log["device_id"] == device_id]
        assert expected_device_logs == actual_device_logs

def test_get_device_logs_default_limit():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {},
        "multiValueQueryStringParameters": {
            "device_id": ["1"]
        },
    }

    # Act
    response = module.get_device_management(event, None)

    # Assert
    assert response != None
    assert response.get("statusCode") == 200

    logs = json.loads(response["body"])
    assert logs != None

    assert len(logs) == 5

def test_get_device_logs_no_limit():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "limit": "-1"
        },
        "multiValueQueryStringParameters": {
            "device_id": list({str(log["device_id"]) for log in DEVICE_LOG_DATA})
        },
    }

    # Act
    response = module.get_device_management(event, None)

    # Assert
    assert response != None
    assert response.get("statusCode") == 200

    logs = json.loads(response["body"])
    assert logs != None

    assert len(logs) == len(DEVICE_LOG_DATA)

def test_missing_device_id():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {},
        "multiValueQueryStringParameters": {},
    }

    # Act
    response = module.get_device_management(event, None)

    # Assert
    assert response != None
    assert response.get("statusCode") == 400

    body = json.loads(response["body"])
    assert body.get("error") == "Missing required field(s): device_id"

def test_empty_device_id():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {},
        "multiValueQueryStringParameters": {
            "device_id": []
        },
    }

    # Act
    response = module.get_device_management(event, None)

    # Assert
    assert response != None
    assert response.get("statusCode") == 400

    body = json.loads(response["body"])
    assert body.get("error") == "Field device_id must not be empty"

def test_invalid_device_id():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {},
        "multiValueQueryStringParameters": {
            "device_id": ["1.2"]
        },
    }

    # Act
    response = module.get_device_management(event, None)

    # Assert
    assert response != None
    assert response.get("statusCode") == 400

    body = json.loads(response["body"])
    assert body.get("error") == "Invalid device_id format"

def test_invalid_limit():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "limit": "3.2"
        },
        "multiValueQueryStringParameters": {
            "device_id": ["1"]
        },
    }

    # Act
    response = module.get_device_management(event, None)

    # Assert
    assert response != None
    assert response.get("statusCode") == 400

    body = json.loads(response["body"])
    assert body.get("error") == "Invalid limit format"

def test_negative_limit():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "limit": "-2"
        },
        "multiValueQueryStringParameters": {
            "device_id": ["1"]
        },
    }

    # Act
    response = module.get_device_management(event, None)

    # Assert
    assert response != None
    assert response.get("statusCode") == 400

    body = json.loads(response["body"])
    assert body.get("error") == "Limit must not be negative (except -1 for no limit)"

def test_internal_server_exception(monkeypatch):
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "limit": "5"
        },
        "multiValueQueryStringParameters": {
            "device_id": ["1"]
        },
    }

    def raise_error(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(module.device_log_table, "query", raise_error)

    response = module.get_device_management(event, None)

    assert response["statusCode"] == 500

    body = json.loads(response["body"])

    assert "Internal server error" in body.get("error")