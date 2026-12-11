import base64
import quopri

from app.clients.gmail_client import _encode_message


def _decode_raw(raw: str) -> str:
    return base64.urlsafe_b64decode(raw.encode("utf-8")).decode("utf-8", errors="replace")


def test_encode_message_plain_only():
    raw = _encode_message(to=["a@example.com"], subject="Hi", body="Hello")
    decoded = _decode_raw(raw)
    assert "Content-Type: text/plain" in decoded
    assert "Hello" in decoded or "SGVsbG8=" in decoded


def test_encode_message_multipart_html():
    raw = _encode_message(
        to=["a@example.com"],
        subject="Briefing",
        body="**Hello**",
        html_body="<p><strong>Hello</strong></p>",
    )
    decoded = _decode_raw(raw)
    assert "multipart/alternative" in decoded
    assert "text/html" in decoded
    # MIME may base64 or quoted-printable the HTML part.
    assert (
        "<strong>Hello</strong>" in decoded
        or "PHA+PHN0cm9uZz5IZWxsbzwvc3Ryb25nPjwvcD4=" in decoded
        or "Hello" in quopri.decodestring(decoded.encode("utf-8", errors="ignore")).decode(
            "utf-8", errors="ignore"
        )
    )
