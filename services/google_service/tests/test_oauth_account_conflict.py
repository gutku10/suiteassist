"""OAuth identity uses Google email as the canonical user_id."""

from app.services.oauth_service import OAuthAccountConflictError


def test_oauth_account_conflict_error_message():
    err = OAuthAccountConflictError("google_account_already_linked_to_another_workspace")
    assert "google_account_already_linked" in str(err)
