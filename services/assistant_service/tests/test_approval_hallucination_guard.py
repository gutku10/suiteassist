"""Guard against claiming an approval was queued when no tool ran."""

from app.services.chat_service import _correct_hallucinated_approval_claim


def test_passes_through_when_request_tool_ran():
    text = "Queued create_calendar_event for approval_id=12."
    assert (
        _correct_hallucinated_approval_claim(
            text,
            tool_trace=["request_create_calendar_event"],
            pending_for_conversation=[],
        )
        == text
    )


def test_rewrites_false_queued_claim():
    text = 'I have already queued the event "SuiteAssist". Please confirm.'
    fixed = _correct_hallucinated_approval_claim(
        text,
        tool_trace=[],
        pending_for_conversation=[],
    )
    assert "queued the event" not in fixed.lower() or "ask me again" in fixed.lower()
    assert "Approve/Reject" in fixed


def test_keeps_normal_reply_without_queue_language():
    text = "Your calendar is free after 5 PM."
    assert (
        _correct_hallucinated_approval_claim(
            text,
            tool_trace=[],
            pending_for_conversation=[],
        )
        == text
    )
