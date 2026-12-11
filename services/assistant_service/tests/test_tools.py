"""Tool builder tests for approval-gated side effects."""

from app.agent.tools import build_tools


class FakeDB:
    def __init__(self):
        self.added = []
        self._id = 1

    def add(self, obj):
        obj.id = self._id
        self._id += 1
        self.added.append(obj)

    def commit(self):
        return None

    def refresh(self, obj):
        return None


def test_request_send_email_queues_approval(monkeypatch):
    db = FakeDB()
    tools = {tool.name: tool for tool in build_tools(user_id="demo-user", conversation_id=9, db=db)}
    result = tools["request_send_email"].invoke(
        {"to": "a@example.com", "subject": "Hello", "body": "World"}
    )
    assert "approval_id=1" in result
    assert db.added[0].action_type == "send_email"
    assert db.added[0].payload["to"] == ["a@example.com"]


def test_request_send_email_rejects_invalid_recipient():
    db = FakeDB()
    tools = {tool.name: tool for tool in build_tools(user_id="demo-user", conversation_id=9, db=db)}
    result = tools["request_send_email"].invoke(
        {"to": "not-an-email", "subject": "Hello", "body": "World"}
    )
    assert result.startswith("Error:")
    assert db.added == []
