import importlib
import json

def load_module():
    """
    Import (or reload) the Lambda after Moto has created the mocked AWS
    resources. This ensures the module's global DynamoDB objects point at
    Moto instead of real AWS.
    """
    # DO NOT IMPORT THE FUNCTION UP TOP, IMPORT IT IN THIS FUNCTION
    module = importlib.import_module("lambdas.public_api.registration.registration_post")
    return importlib.reload(module)

def test_pre_register_device_success():
    # Arrange
    module = load_module()

    event = {
        "body": json.dumps({
            "device_name": "Test Device",
            "device_serial": "ABC123"
        })
    }

    # Act
    response = module.pre_register_device(event, None)

    # Assert
    assert response["statusCode"] == 200

    body = json.loads(response["body"])

    assert body["message"] == "Device registered successfully"
    assert "device_id" in body
    assert "registration_id" in body

    device = module.device_table.get_item(Key={"id": body["device_id"]})["Item"]

    assert device["name"] == "Test Device"

    registration = module.registration_table.get_item(Key={"registration_id": body["registration_id"]})["Item"]

    assert registration["device_id"] == body["device_id"]

def test_missing_device_name():
    # Arrange
    module = load_module()

    event = {
        "body": json.dumps({
            "device_serial": "ABC123"
        })
    }

    # Act
    response = module.pre_register_device(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert body["error"] == "Missing required field: device_name"


def test_missing_device_serial():
    # Arrange
    module = load_module()

    event = {
        "body": json.dumps({
            "device_name": "Trail Counter"
        })
    }

    # Act
    response = module.pre_register_device(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert body["error"] == "Missing required field: device_serial"


def test_duplicate_device_name():
    # Arrange
    module = load_module()

    module.device_table.put_item(
        Item={
            "id": 1,
            "name": "Existing Device",
            "is_blocked": False,
            "is_archived": False,
        }
    )

    event = {
        "body": json.dumps({
            "device_name": "Existing Device",
            "device_serial": "ABC123"
        })
    }

    # Act
    response = module.pre_register_device(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert "already exists" in body["error"]

def test_invalid_json():
    # Arrange
    module = load_module()

    event = {
        "body": "{invalid json"
    }

    # Act
    response = module.pre_register_device(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

def test_secret_creation_failure(monkeypatch):
    # Arrange
    module = load_module()

    def raise_exception(**kwargs):
        raise Exception("Secrets Manager failed")

    monkeypatch.setattr(
        module.secrets_client,
        "create_secret",
        raise_exception
    )

    event = {
        "body": json.dumps({
            "device_name": "Device A",
            "device_serial": "12345"
        })
    }

    # Act
    response = module.pre_register_device(event, None)

    # Assert
    assert response["statusCode"] == 500

def test_device_put_failure(monkeypatch):
    # Arrange
    module = load_module()

    def raise_exception(**kwargs):
        raise Exception("DynamoDB failure")

    monkeypatch.setattr(
        module.device_table,
        "put_item",
        raise_exception
    )

    event = {
        "body": json.dumps({
            "device_name": "Device A",
            "device_serial": "12345"
        })
    }

    # Act
    response = module.pre_register_device(event, None)

    # Assert
    assert response["statusCode"] == 500