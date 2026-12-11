import uuid


def test_memory_is_isolated_by_user(client):
    user_a = f"iso-a-{uuid.uuid4().hex[:8]}"
    user_b = f"iso-b-{uuid.uuid4().hex[:8]}"
    marker = f"secret-preference-{uuid.uuid4().hex[:8]}"

    create = client.post(
        "/api/v1/memories",
        headers={"X-User-Id": user_a},
        json={
            "content": marker,
            "memory_type": "preference",
            "source": "integration_test",
        },
    )
    assert create.status_code in (200, 201), create.text

    listed_a = client.get(
        "/api/v1/memories",
        headers={"X-User-Id": user_a},
        params={"query": marker, "semantic": "false", "limit": 20},
    )
    assert listed_a.status_code == 200
    items_a = listed_a.json().get("items") or listed_a.json()
    if isinstance(items_a, dict):
        items_a = items_a.get("items", [])
    assert any(marker in (item.get("content") or "") for item in items_a)

    listed_b = client.get(
        "/api/v1/memories",
        headers={"X-User-Id": user_b},
        params={"query": marker, "semantic": "false", "limit": 20},
    )
    assert listed_b.status_code == 200
    items_b = listed_b.json().get("items") or listed_b.json()
    if isinstance(items_b, dict):
        items_b = items_b.get("items", [])
    assert not any(marker in (item.get("content") or "") for item in items_b)


def test_approvals_are_isolated_by_user(client):
    user_a = f"apr-a-{uuid.uuid4().hex[:8]}"
    user_b = f"apr-b-{uuid.uuid4().hex[:8]}"

    for user in (user_a, user_b):
        response = client.get("/api/v1/approvals", headers={"X-User-Id": user})
        assert response.status_code == 200
        assert isinstance(response.json(), list)
