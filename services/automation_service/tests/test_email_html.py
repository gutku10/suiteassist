from app.services.email_html import markdown_to_email_html


def test_markdown_to_email_html_renders_bold_and_lists():
    html = markdown_to_email_html("## Top Meeting\n\n- **23:00 IST**: Standup")
    assert "<h3>Top Meeting</h3>" in html
    assert "<strong>23:00 IST</strong>" in html
    assert "<ul>" in html
    assert "<li>" in html


def test_markdown_to_email_html_escapes_raw_html():
    html = markdown_to_email_html("Hello <script>alert(1)</script>")
    assert "<script>" not in html
    assert "&lt;script&gt;" in html
