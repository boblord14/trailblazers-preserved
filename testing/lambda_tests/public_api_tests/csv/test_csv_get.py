import importlib
import json


def load_module():
    """
    Import (or reload) the Lambda after Moto has created the mocked AWS
    resources. This ensures the module's global DynamoDB objects point at
    Moto instead of real AWS.
    """
    # DO NOT IMPORT THE FUNCTION UP TOP, IMPORT IT IN THIS FUNCTION
    module = importlib.import_module("lambdas.public_api.csv.csv_get")
    return importlib.reload(module)

def test_export_single_trail():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "start_time": "2025-01-01T00:00:00-05:00",
            "end_time": "2025-01-02T00:00:00-05:00",
            "granularity": "day"
        },
        "multiValueQueryStringParameters": {
            "trail_id": ["1", "2"]
        }
    }

    # Act
    response = module.create_and_fill_csv(event, None)

    # Assert
    assert response["statusCode"] == 200

    body = json.loads(response["body"])

    assert "url" in body

def test_export_multiple_trails():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "start_time": "2025-01-01T00:00:00-05:00",
            "end_time": "2025-01-02T00:00:00-05:00",
            "granularity": "day"
        },
        "multiValueQueryStringParameters": {
            "trail_id": ["1"]
        }
        
    }

    # Act
    response = module.create_and_fill_csv(event, None)

    # Assert
    assert response["statusCode"] == 200

    body = json.loads(response["body"])

    assert "url" in body

def test_year_grandularity():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "start_time": "2025-01-01T00:00:00-05:00",
            "end_time": "2025-01-02T00:00:00-05:00",
            "granularity": "year"
        },
        "multiValueQueryStringParameters": {
            "trail_id": ["1"]
        }
        
    }

    # Act
    response = module.create_and_fill_csv(event, None)

    # Assert
    assert response["statusCode"] == 200

def test_missing_trail_id():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {},
        "multiValueQueryStringParameters": {}
    }

    # Act
    response = module.create_and_fill_csv(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert body["error"] == "Missing required field(s): trail_id"

def test_invalid_trail_id():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "start_time": "2025-01-01T00:00:00-05:00",
            "end_time": "2025-01-02T00:00:00-05:00",
            "granularity": "day"
        },
        "multiValueQueryStringParameters": {
            "trail_id": ["abc"]
        }
        
    }

    # Act
    response = module.create_and_fill_csv(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert body["error"] == "Invalid trail_id_list format"

def test_missing_start_time():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "end_time": "2025-01-02T00:00:00-05:00",
            "granularity": "day"
        },
        "multiValueQueryStringParameters": {
            "trail_id": ["1"]
        }
        
    }

    # Act
    response = module.create_and_fill_csv(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert body["error"] == "Missing required field: start_time"


def test_missing_end_time():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "start_time": "2025-01-01T00:00:00-05:00",
            "granularity": "day"
        },
        "multiValueQueryStringParameters": {
            "trail_id": ["1"]
        }
        
    }

    # Act
    response = module.create_and_fill_csv(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert body["error"] == "Missing required field: end_time"

def test_invalid_granularity():
    # Arrange
    module = load_module()

    event = {
        "queryStringParameters": {
            "start_time": "2025-01-01T00:00:00-05:00",
            "end_time": "2025-01-02T00:00:00-05:00",
            "granularity": "invalid"
        },
        "multiValueQueryStringParameters": {
            "trail_id": ["1"]
        }
        
    }

    # Act
    response = module.create_and_fill_csv(event, None)

    # Assert
    assert response["statusCode"] == 400

    body = json.loads(response["body"])

    assert "Invalid granularity" in body["error"]

def test_internal_error(monkeypatch):
    module = load_module()

    event = {
        "queryStringParameters": {
            "start_time": "2025-01-01T00:00:00-05:00",
            "end_time": "2025-01-02T00:00:00-05:00",
            "granularity": "day"
        },
        "multiValueQueryStringParameters": {
            "trail_id": ["1"]
        }
    }

    def raise_error(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(module.s3_client, "upload_file", raise_error)

    response = module.create_and_fill_csv(event, None)

    assert response["statusCode"] == 500

    body = json.loads(response["body"])
    assert "Internal server error" in body["error"]
