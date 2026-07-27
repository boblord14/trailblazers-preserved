import importlib
import json

from datetime import datetime, timedelta
from freezegun import freeze_time

def load_module():
    """
    Import (or reload) the Lambda after Moto has created the mocked AWS
    resources. This ensures the module"s global DynamoDB objects point at
    Moto instead of real AWS.
    """
    # DO NOT IMPORT THE FUNCTION UP TOP, IMPORT IT IN THIS FUNCTION
    module = importlib.import_module("lambdas.cleanup_lambda")
    return importlib.reload(module)


def test_cleanup_no_files():
    # Arrange
    module = load_module()

    # Act
    response = module.cleanup(None, None)

    # Assert
    assert response == {'message': 'No files to delete.'}

def test_cleanup_old_file(aws_environment):
    # Arrange
    module = load_module()

    s3 = aws_environment["s3"]

    custom_time = (datetime.now() - timedelta(hours=49)).isoformat()
    
    with freeze_time(custom_time):
        module.s3.put_object(
            Bucket=s3["csv_bucket"],
            Key="delete-file.txt",
            Body="This Will Be Deleted"
        )

    # Act
    response = module.cleanup(None, None)

    # Assert
    assert response == {'message': f'Deleted 1 files.'}

    objects = module.s3.list_objects_v2(Bucket=s3["csv_bucket"])["KeyCount"]
    assert objects == 0

def test_dont_cleanup_new_file(aws_environment):
    # Arrange
    module = load_module()

    s3 = aws_environment["s3"]

    custom_time = (datetime.now() - timedelta(hours=27)).isoformat()
    
    with freeze_time(custom_time):
        module.s3.put_object(
            Bucket=s3["csv_bucket"],
            Key="keep-file.txt",
            Body="This Won't Be Deleted"
        )

    # Act
    response = module.cleanup(None, None)

    # Assert
    assert response == {'message': 'No files older than their expiration dates'}

    objects = module.s3.list_objects_v2(Bucket=s3["csv_bucket"])["KeyCount"]
    assert objects == 1

def test_cleanup_old_hash(aws_environment):
    # Arrange
    module = load_module()

    s3 = aws_environment["s3"]

    custom_time = (datetime.now() - timedelta(days=40)).isoformat()
    
    with freeze_time(custom_time):
        module.s3.put_object(
            Bucket=s3["csv_bucket"],
            Key="import-hashes/0000000000000000000000000000000000000000000000000000000000000000.json",
            Body="This Will Be Deleted"
        )

    # Act
    response = module.cleanup(None, None)

    # Assert
    assert response == {'message': f'Deleted 1 files.'}

    objects = module.s3.list_objects_v2(Bucket=s3["csv_bucket"])["KeyCount"]
    assert objects == 0

def test_dont_cleanup_new_hash(aws_environment):
    # Arrange
    module = load_module()

    s3 = aws_environment["s3"]

    custom_time = (datetime.now() - timedelta(days=14)).isoformat()
    
    with freeze_time(custom_time):
        module.s3.put_object(
            Bucket=s3["csv_bucket"],
            Key="import-hashes/0000000000000000000000000000000000000000000000000000000000000000.json",
            Body="This Won't Be Deleted"
        )

    # Act
    response = module.cleanup(None, None)

    # Assert
    assert response == {'message': 'No files older than their expiration dates'}

    objects = module.s3.list_objects_v2(Bucket=s3["csv_bucket"])["KeyCount"]
    assert objects == 1