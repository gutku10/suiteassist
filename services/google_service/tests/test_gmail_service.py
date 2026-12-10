"""Gmail service tests focused on label semantics (no live Google calls)."""

from app.schemas.gmail import ModifyLabelsRequest
from app.services import gmail_service


def test_modify_email_labels_maps_read_and_archive(monkeypatch):
    captured = {}

    def fake_credentials(_db, _user_id):
        return object()

    def fake_modify(credentials, message_id, *, add_label_ids, remove_label_ids):
        captured["message_id"] = message_id
        captured["add"] = add_label_ids
        captured["remove"] = remove_label_ids
        return {"id": message_id, "labelIds": add_label_ids}

    monkeypatch.setattr(gmail_service, "build_user_credentials", fake_credentials)
    monkeypatch.setattr(gmail_service.gmail_client, "modify_labels", fake_modify)

    payload = ModifyLabelsRequest(mark_as_read=True, archive=True, add_label_ids=["IMPORTANT"])
    result = gmail_service.modify_email_labels(None, "user-1", "msg-1", payload)

    assert result["id"] == "msg-1"
    assert captured["add"] == ["IMPORTANT"]
    assert "UNREAD" in captured["remove"]
    assert "INBOX" in captured["remove"]
