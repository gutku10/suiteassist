"""Same provisional identity shares gateway data across clients."""

import uuid


def test_same_user_id_shares_conversation_list(client):
    user_id = f"sync-{uuid.uuid4().hex[:8]}"

    # Simulate web client creating a conversation.
    created = client.post(
        "/api/v1/conversations",
        headers={"X-User-Id": user_id},
        json={},
    )
    assert created.status_code in (200, 201), created.text
    conversation_id = created.json()["id"]

    # Simulate extension/mobile reading with the same identity.
    listed = client.get("/api/v1/conversations", headers={"X-User-Id": user_id})
    assert listed.status_code == 200
    ids = [item["id"] for item in listed.json()]
    assert conversation_id in ids

    other = client.get(
        "/api/v1/conversations",
        headers={"X-User-Id": f"other-{uuid.uuid4().hex[:8]}"},
    )
    assert other.status_code == 200
    other_ids = [item["id"] for item in other.json()]
    assert conversation_id not in other_ids
