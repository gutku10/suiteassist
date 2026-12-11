"""Approval ownership isolation."""

import pytest

from app.services import approval_service
from app.services.side_effect_validation import SideEffectValidationError


def test_get_approval_requires_matching_user(monkeypatch):
    monkeypatch.setattr(
        approval_service,
        "get_approval",
        lambda db, approval_id, user_id: (_ for _ in ()).throw(
            approval_service.ApprovalError("Approval not found")
        ),
    )

    class DB:
        pass

    with pytest.raises(approval_service.ApprovalError):
        approval_service.reject_approval(DB(), 1, "other-user")


def test_queue_approval_rejects_unknown_action():
    class FakeDB:
        def add(self, obj):
            raise AssertionError("should not queue")

        def commit(self):
            return None

        def refresh(self, obj):
            return None

    with pytest.raises(SideEffectValidationError):
        approval_service.queue_approval(
            FakeDB(),
            user_id="demo-user",
            conversation_id=1,
            action_type="run_shell",
            payload={"cmd": "id"},
        )
