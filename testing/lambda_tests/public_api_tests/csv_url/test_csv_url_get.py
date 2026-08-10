import importlib
import json
import re

def load_module():
    """
    Import (or reload) the Lambda after Moto has created the mocked AWS
    resources. This ensures the module"s global DynamoDB objects point at
    Moto instead of real AWS.
    """
    # DO NOT IMPORT THE FUNCTION UP TOP, IMPORT IT IN THIS FUNCTION
    module = importlib.import_module("lambdas.public_api.csv_url.csv_url_get")
    return importlib.reload(module)

# The URL generated cannot actually be used since moto can generate a real URL, so that part is not part of testing

def test_get_csv_url(aws_environment):
    # Arrange
    module = load_module()

    s3 = aws_environment["s3"]

    # Act
    response = module.generate_url(None, None)

    # Assert
    assert response != None
    assert response.get("statusCode") == 200

    body = json.loads(response["body"])
    assert body != None
    assert "uploadUrl" in body
    assert "s3FilePath" in body

    uploadUrl = body["uploadUrl"]
    s3FilePath = body["s3FilePath"]

    urlPattern = f"^https://{s3['csv_bucket']}.s3.amazonaws.com/tmp-upload/(.+?)/trail_data.csv\?AWSAccessKeyId=(.+?)&Expires=([0-9]+?)$"
    assert re.match(urlPattern, uploadUrl)

    pathPattern = "^tmp-upload/(.+?)/trail_data.csv$"
    assert re.match(pathPattern, s3FilePath)

def test_internal_server_exception(monkeypatch):
    # Arrange
    module = load_module()

    def raise_error(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(module.s3_client, "generate_presigned_url", raise_error)

    response = module.generate_url({}, None)

    assert response["statusCode"] == 500

    body = json.loads(response["body"])

    assert "Internal server error" in body.get("error")