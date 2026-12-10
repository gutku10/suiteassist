"""Approval queue and reject unit tests using SQLite-free fakes."""

from types import SimpleNamespace

from app.services import approval_service


class FakeDB:
    def __init__(self):
        self.rows = []
        self._id = 1

    def add(self, obj):
        obj.id = self._id
        self._id += 1
        self.rows.append(obj)

    def commit(self):
        return None

    def refresh(self, obj):
        return None

    def scalar(self, statement):
        # Not used by queue_approval
        return None


def test_queue_approval_creates_pending_row():
    db = FakeDB()
    approval = approval_service.queue_approval(
        db,
        user_id="demo-user",
        conversation_id=1,
        action_type="send_email",
        payload={"to": ["a@example.com"], "subject": "Hi", "body": "Hello"},
    )
    assert approval.status == "pending"
    assert approval.action_type == "send_email"
    assert approval.id == 1


def test_reject_approval_updates_status(monkeypatch):
    approval = SimpleNamespace(
        id=7,
        user_id="demo-user",
        status="pending",
        resolved_at=None,
    )

    class DB:
        def commit(self):
            return None

        def refresh(self, obj):
            return None

    monkeypatch.setattr(approval_service, "get_approval", lambda db, approval_id, user_id: approval)
    result = approval_service.reject_approval(DB(), 7, "demo-user")
    assert result.status == "rejected"
    assert result.resolved_at is not None
