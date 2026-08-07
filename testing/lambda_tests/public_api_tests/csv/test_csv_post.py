import importlib
import json


def load_module():
    """
    Import (or reload) the Lambda after Moto has created the mocked AWS
    resources. This ensures the module's global DynamoDB objects point at
    Moto instead of real AWS.
    """
    # DO NOT IMPORT THE FUNCTION UP TOP, IMPORT IT IN THIS FUNCTION
    module = importlib.import_module("lambdas.public_api.csv.csv_post")
    return importlib.reload(module)
    
def test_missing_csv_file_path():
    # Arrange
    module = load_module()

    event = {
        "body": json.dumps({})
    }

    # Act
    response = module.parse_csv_and_export_data(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])
    assert "No csv_file_path provided" in body["error"]
    assert body["importSuccess"] is False

def test_invalid_path():
    # Arrange
    module = load_module()

    event = {
        "body": json.dumps({
            "csv_file_path": "bad/path.csv"
        })
    }

    # Act
    response = module.parse_csv_and_export_data(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])
    assert "Invalid csv_file_path" in body["error"]

    body = json.loads(response["body"])

def test_internal_error(monkeypatch):
    module = load_module()

    def raise_error(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(module.s3_client, "get_object", raise_error)

    event = {
        "body": json.dumps({
            "csv_file_path": "tmp-upload/12345678-1234-1234-1234-123456789abc/trail_data.csv"
        })
    }

    response = module.parse_csv_and_export_data(event, None)

    assert response["statusCode"] == 500

    body = json.loads(response["body"])
    assert body["importSuccess"] is False
    assert "Internal server error" in body["error"]

def test_duplicate_file(monkeypatch):
    module = load_module()

    class FakeBody:
        def read(self):
            return (
                b"Device ID,Count,Start Timestamp,Battery %\n"
                b"1,5,1735707600,90\n"
            )

    monkeypatch.setattr(
        module.s3_client,
        "get_object",
        lambda **kwargs: {
            "ContentLength": 100,
            "Body": FakeBody()
        }
    )

    monkeypatch.setattr(module, "is_duplicate_hash", lambda _: True)

    event = {
        "body": json.dumps({
            "csv_file_path": "tmp-upload/12345678-1234-1234-1234-123456789abc/trail_data.csv"
        })
    }

    response = module.parse_csv_and_export_data(event, None)

    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert "already been uploaded" in body["error"]
    assert body["importSuccess"] is False

def test_file_too_large(monkeypatch):
    module = load_module()

    class FakeBody:
        def read(self):
            return b""

    monkeypatch.setattr(module.s3_client, "get_object",
        lambda **kwargs: {
            "ContentLength": 6 * 1024 * 1024,
            "Body": FakeBody()
        }
    )

    event = {
        "body": json.dumps({
            "csv_file_path": "tmp-upload/12345678-1234-1234-1234-123456789abc/trail_data.csv"
        })
    }

    response = module.parse_csv_and_export_data(event, None)

    assert response["statusCode"] == 400

def test_invalid_headers(monkeypatch):
    module = load_module()

    class FakeBody:
        def read(self):
            return b"A,B,C,D\n"

    monkeypatch.setattr(module.s3_client, "get_object",
        lambda **kwargs: {
            "ContentLength": 100,
            "Body": FakeBody()
        }
    )

    monkeypatch.setattr(module, "is_duplicate_hash", lambda _: False)

    event = {
        "body": json.dumps({
            "csv_file_path": "tmp-upload/12345678-1234-1234-1234-123456789abc/trail_data.csv"
        })
    }

    response = module.parse_csv_and_export_data(event, None)

    assert response["statusCode"] == 400