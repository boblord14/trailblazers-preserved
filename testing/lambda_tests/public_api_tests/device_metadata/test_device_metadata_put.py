import importlib
import json

def load_module():
    module = importlib.import_module(
        "lambdas.public_api.device_metadata.device_metadata_put"
    )
    return importlib.reload(module)

def test_create_new_association(monkeypatch):
    module = load_module()

    monkeypatch.setattr(
        module.device_trail_table,
        "query",
        lambda **kwargs: {"Items": []}
    )

    monkeypatch.setattr(module, "get_next_device_trail_id", lambda: 5)

    created = {}

    def fake_put_item(**kwargs):
        created.update(kwargs)

    monkeypatch.setattr(module.device_trail_table, "put_item", fake_put_item)

    event = {
        "body": {
            "device_id": "1",
            "trail_id": 2
        }
    }

    response = module.update_device_trail_association(event, None)

    assert response["statusCode"] == 200
    assert created["Item"]["id"] == 5
    assert created["Item"]["device_id"] == 1
    assert created["Item"]["trail_id"] == 2

def test_same_association(monkeypatch):
    module = load_module()

    existing = [{
        "id": 1,
        "device_id": 1,
        "trail_id": 2,
        "date_installed": 100
    }]

    monkeypatch.setattr(
        module.device_trail_table,
        "query",
        lambda **kwargs: {"Items": existing}
    )

    called = False

    def mock_put_item(**kwargs):
        nonlocal called
        called = True

    monkeypatch.setattr(
        module.device_trail_table,
        "put_item",
        mock_put_item
    )

    response = module.update_device_trail_association(
        {"body": {"device_id": 1, "trail_id": 2}},
        None
    )

    assert response["statusCode"] == 400
    assert called is False
    assert "This device is already installed on this trail, nothing to update" in response["body"]

def test_change_trail(monkeypatch):
    module = load_module()

    calls = {"query": 0}

    def fake_query(**kwargs):
        calls["query"] += 1

        if calls["query"] == 1:
            return {
                "Items": [{
                    "id": 1,
                    "device_id": 1,
                    "trail_id": 1,
                    "date_installed": 100,
                    "date_associated": 99
                }]
            }

        return {"Items": []}

    monkeypatch.setattr(module.device_trail_table, "query", fake_query)

    monkeypatch.setattr(module, "get_next_device_trail_id", lambda: 2)

    updated = []
    inserted = []

    monkeypatch.setattr(
        module.device_trail_table,
        "update_item",
        lambda **kwargs: updated.append(kwargs)
    )

    monkeypatch.setattr(
        module.device_trail_table,
        "put_item",
        lambda **kwargs: inserted.append(kwargs)
    )

    response = module.update_device_trail_association(
        {"body": {"device_id": 1, "trail_id": 2}},
        None
    )

    assert response["statusCode"] == 200
    assert len(updated) == 1
    assert len(inserted) == 1

def test_replace_device_on_trail(monkeypatch):
    module = load_module()

    calls = {"query": 0}

    def fake_query(**kwargs):
        calls["query"] += 1

        if calls["query"] == 1:
            return {"Items": []}

        return {
            "Items": [{
                "id": 2,
                "device_id": 99,
                "trail_id": 5,
                "date_associated": 122,
                "date_installed": 123
            }]
        }

    monkeypatch.setattr(module.device_trail_table, "query", fake_query)
    monkeypatch.setattr(module, "get_next_device_trail_id", lambda: 10)

    updates = []

    monkeypatch.setattr(
        module.device_trail_table,
        "update_item",
        lambda **kwargs: updates.append(kwargs)
    )

    monkeypatch.setattr(
        module.device_trail_table,
        "put_item",
        lambda **kwargs: None
    )

    response = module.update_device_trail_association(
        {"body": {"device_id": "1", "trail_id": 5}},
        None
    )

    assert response["statusCode"] == 200
    assert len(updates) == 1

def test_remove_device_from_trail(monkeypatch):
    module = load_module()

    monkeypatch.setattr(
        module.device_trail_table,
        "query",
        lambda **kwargs: {
            "Items": [{
                "id": 1,
                "device_id": 1,
                "trail_id": 5,
                "date_associated": 99,
                "date_installed": 100
            }]
        }
    )

    updated = []

    monkeypatch.setattr(
        module.device_trail_table,
        "update_item",
        lambda **kwargs: updated.append(kwargs)
    )

    response = module.update_device_trail_association(
        {"body": {"device_id": "1", "trail_id": 0}},
        None
    )

    assert response["statusCode"] == 200
    assert len(updated) == 1

def test_missing_device_id():
    module = load_module()

    response = module.update_device_trail_association(
        {"body": {"trail_id": 1}},
        None
    )

    assert response["statusCode"] == 400

def test_missing_trail_id():
    module = load_module()

    response = module.update_device_trail_association(
        {"body": {"device_id": "1"}},
        None
    )

    assert response["statusCode"] == 400

def test_invalid_device_id():
    module = load_module()

    response = module.update_device_trail_association(
        {
            "body": {
                "device_id": "abc",
                "trail_id": 1
            }
        },
        None
    )

    assert response["statusCode"] == 400

    body = json.loads(response["body"])
    assert body["error"] == "Invalid device_id format"

def test_invalid_trail_id():
    module = load_module()

    response = module.update_device_trail_association(
        {
            "body": {
                "device_id": "1",
                "trail_id": "abc"
            }
        },
        None
    )

    assert response["statusCode"] == 400

    body = json.loads(response["body"])
    assert body["error"] == "Invalid trail_id format"

def test_database_exception(monkeypatch):
    module = load_module()

    def boom(**kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(module.device_trail_table, "query", boom)

    response = module.update_device_trail_association(
        {
            "body": {
                "device_id": "1",
                "trail_id": 2
            }
        },
        None
    )

    assert response["statusCode"] == 500

    body = json.loads(response["body"])
    assert "Internal server error" in body["error"]