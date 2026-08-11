import importlib
import json
import pytest
from botocore.exceptions import ClientError

def load_module():
    """
    Import (or reload) the Lambda after Moto has created the mocked AWS
    resources. This ensures the module's global DynamoDB objects point at
    Moto instead of real AWS.
    """
    # DO NOT IMPORT THE FUNCTION UP TOP, IMPORT IT IN THIS FUNCTION
    module = importlib.import_module("lambdas.public_api.registration.registration_put")
    return importlib.reload(module)

@pytest.mark.skip(reason="test bugged")
def test_update_device_name():
    # Arrange
    module = load_module()

    module.registration_table.update_item(
        Key={"registration_id": 1},
        UpdateExpression="SET date_registered = :d",
        ExpressionAttributeValues={ ":d": -1}
    )

    device = module.device_table.get_item(Key={"id": 1})["Item"]
    old_name = device["name"]

    module.secrets_client.create_secret(
        Name=old_name,
        SecretString=json.dumps({
            "device_name": old_name,
            "device_ser_no": "ABC123"
        })
    )

    event = {
        "body": json.dumps({
            "registration_id": 1,
            "device_name": "NEW123456"
        })
    }

    # Act
    response = module.edit_registration(event, None)

    # Assert
    assert response["statusCode"] == 200

    device = module.device_table.get_item(Key={"id": 1})["Item"]
    assert device["name"] == "NEW123456"

    secret = module.secrets_client.get_secret_value(SecretId="NEW123456")

    secret = json.loads(secret["SecretString"])

    assert secret["device_name"] == "NEW123456"
    assert secret["device_ser_no"] == "ABC123"

    with pytest.raises(ClientError):
        module.secrets_client.get_secret_value(SecretId=old_name)

@pytest.mark.skip(reason="test bugged")
def test_update_device_serial():
    # Arrange
    module = load_module()

    module.registration_table.update_item(
        Key={"registration_id": 1},
        UpdateExpression="SET date_registered = :d",
        ExpressionAttributeValues={ ":d": -1}
    )

    device = module.device_table.get_item(Key={"id": 1})["Item"]
    old_name = device["name"]

    module.secrets_client.create_secret(
        Name=old_name,
        SecretString=json.dumps({
            "device_name": old_name,
            "device_ser_no": "ABC123"
        })
    )

    event = {
        "body": json.dumps({
            "registration_id": 1,
            "device_serial": "SERIAL999"
        })
    }

    # Act
    response = module.edit_registration(event, None)

    # Assert
    assert response["statusCode"] == 200

    device = module.device_table.get_item(Key={"id": 1})["Item"]
    assert device["name"] == old_name

    secret = module.secrets_client.get_secret_value(SecretId=old_name)

    secret = json.loads(secret["SecretString"])

    assert secret["device_name"] == old_name
    assert secret["device_ser_no"] == "SERIAL999"

@pytest.mark.skip(reason="test bugged")
def test_update_device_name_and_serial():
    # Arrange
    module = load_module()

    module.registration_table.update_item(
        Key={"registration_id": 1},
        UpdateExpression="SET date_registered = :d",
        ExpressionAttributeValues={":d": -1}
    )

    device = module.device_table.get_item(Key={"id": 1})["Item"]
    old_name = device["name"]

    module.secrets_client.create_secret(
        Name=old_name,
        SecretString=json.dumps({
            "device_name": old_name,
            "device_ser_no": "ABC123"
        })
    )

    event = {
        "body": json.dumps({
            "registration_id": 1,
            "device_name": "Updated Device",
            "device_serial": "SERIAL999"
        })
    }

    # Act
    response = module.edit_registration(event, None)

    # Assert
    assert response["statusCode"] == 200

    device = module.device_table.get_item(Key={"id": 1})["Item"]
    assert device["name"] == "Updated Device"

    secret = module.secrets_client.get_secret_value(SecretId="Updated Device")

    secret = json.loads(secret["SecretString"])

    assert secret["device_name"] == "Updated Device"
    assert secret["device_ser_no"] == "SERIAL999"

    with pytest.raises(ClientError):
        module.secrets_client.get_secret_value(SecretId=old_name)


def test_missing_registration_id():
    # Arrange
    module = load_module()

    event = {
        "body": json.dumps({
            "device_name": "New Device"
        })
    }

    # Act
    response = module.edit_registration(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert body["error"] == "Missing required field: registration_id"

def test_missing_device_name_and_serial():
    # Arrange
    module = load_module()

    event = {
        "body": json.dumps({
            "registration_id": 1
        })
    }

    # Act
    response = module.edit_registration(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert "One of either device_name or device_serial must be present" in body["error"]

def test_registration_not_found():
    # Arrange
    module = load_module()

    event = {
        "body": json.dumps({
            "device_name": "New Device",
            "registration_id": 9999
        })
    }

    # Act
    response = module.edit_registration(event, None)

    # Assert
    assert response["statusCode"] == 404

    body = json.loads(response["body"])

    assert body["error"] == "Registration not found"

def test_registration_already_active():
    # Arrange
    module = load_module()

    module.registration_table.update_item(
        Key={"registration_id": 1},
        UpdateExpression="SET date_registered = :d",
        ExpressionAttributeValues={":d": 0}
    )

    event = {
        "body": json.dumps({
            "device_name": "New Device",
            "registration_id": 1
        })
    }

    # Act
    response = module.edit_registration(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert "Cannot edit a registration attached to a connected device" in body["error"]

def test_registered_device_missing():
    # Arrange
    module = load_module()

    module.registration_table.update_item(
        Key={"registration_id": 1},
        UpdateExpression="SET date_registered = :d",
        ExpressionAttributeValues={ ":d": -1}
    )

    event = {
        "body": json.dumps({
            "device_name": "New Device",
            "registration_id": 1
        })
    }

    registration = module.registration_table.get_item(Key={"registration_id": 1})["Item"]

    device_id = registration["device_id"]

    module.device_table.delete_item(Key={"id": device_id})

    # Act
    response = module.edit_registration(event, None)

    # Assert
    assert response["statusCode"] == 404

    body = json.loads(response["body"])

    assert body["error"] == "Device id liked to registration entry not found"

def test_duplicate_device_name():
    # Arrange
    module = load_module()

    module.registration_table.update_item(
        Key={"registration_id": 1},
        UpdateExpression="SET date_registered = :d",
        ExpressionAttributeValues={ ":d": -1}
    )

    module.device_table.put_item(
        Item={
            "id": 999,
            "name": "Duplicate Device",
            "is_blocked": False,
            "is_archived": False,
        }
    )

    event = {
        "body": json.dumps({
            "registration_id": 1,
            "device_name": "Duplicate Device"
        })
    }

    # Act
    response = module.edit_registration(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert "already exists" in body["error"]


def test_exception_returns_500(monkeypatch):
    module = load_module()

    event = {
        "body": json.dumps({
            "device_name": "New Device",
            "registration_id": 1
        })
    }

    module.registration_table.update_item(
        Key={"registration_id": 1},
        UpdateExpression="SET date_registered = :d",
        ExpressionAttributeValues={":d": -1}
    )

    def raise_error(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(module.device_table, "update_item", raise_error)

    response = module.edit_registration(event, None)

    assert response["statusCode"] == 500