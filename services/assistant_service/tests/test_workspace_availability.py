"""Workspace id availability checks."""

from app.api.workspaces import WorkspaceAvailability, workspace_availability


class FakeScalarResult:
    def __init__(self, value):
        self._value = value

    def __bool__(self):
        return True


class FakeDB:
    def __init__(self, conversation_count: int = 0, approval_count: int = 0):
        self.conversation_count = conversation_count
        self.approval_count = approval_count
        self.calls = 0

    def scalar(self, _statement):
        self.calls += 1
        if self.calls == 1:
            return self.conversation_count
        return self.approval_count


def test_current_workspace_always_available():
    result = workspace_availability(
        workspace_id="user-a",
        current_user_id="user-a",
        db=FakeDB(conversation_count=5, approval_count=2),
    )
    assert isinstance(result, WorkspaceAvailability)
    assert result.available is True
    assert result.reason == "current"


def test_existing_workspace_with_chats_is_taken():
    result = workspace_availability(
        workspace_id="taken-user",
        current_user_id="fresh-user",
        db=FakeDB(conversation_count=3, approval_count=0),
    )
    assert result.available is False
    assert result.reason == "already_exists"
    assert result.conversation_count == 3


def test_unused_workspace_is_available():
    result = workspace_availability(
        workspace_id="brand-new",
        current_user_id="fresh-user",
        db=FakeDB(conversation_count=0, approval_count=0),
    )
    assert result.available is True
    assert result.reason is None
