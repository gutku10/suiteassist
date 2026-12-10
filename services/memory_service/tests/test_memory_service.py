"""Unit tests for memory create/update helpers with embedding mocked."""

from types import SimpleNamespace

from app.services import memory_service


class FakeDB:
    def __init__(self):
        self.rows = []
        self._id = 1

    def add(self, obj):
        obj.id = self._id
        self._id += 1
        if not hasattr(obj, "metadata_json"):
            obj.metadata_json = None
        self.rows.append(obj)

    def commit(self):
        return None

    def refresh(self, obj):
        return None

    def get(self, model, row_id):
        for row in self.rows:
            if row.id == row_id:
                return row
        return None

    def execute(self, statement, params=None):
        return SimpleNamespace(first=lambda: None, mappings=lambda: [])

    def scalar(self, statement):
        return self.rows[0] if self.rows else None


def test_create_memory_without_embedding(monkeypatch):
    db = FakeDB()

    def boom(_text, settings=None):
        raise memory_service.EmbeddingError("no key")

    monkeypatch.setattr(memory_service, "embed_text", boom)
    row, action = memory_service.create_memory(
        db,
        user_id="demo-user",
        content="Prefers morning meetings",
        memory_type="preference",
        source="conversation",
    )
    assert action == "created"
    assert row.content.startswith("Prefers")
    assert row.embedding is None


def test_parse_extract_candidates():
    from app.services.extraction import _parse_candidates

    raw = '[{"memory_type":"preference","content":"Likes concise emails","confidence":0.9}]'
    items = _parse_candidates(raw)
    assert len(items) == 1
    assert items[0]["memory_type"] == "preference"
