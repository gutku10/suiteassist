"""In-memory-style unit test for memory list filtering logic via fake session."""

from types import SimpleNamespace

from app.services import memory_service


class FakeScalars:
    def __init__(self, rows):
        self.rows = rows

    def __iter__(self):
        return iter(self.rows)


class FakeDB:
    def __init__(self, rows):
        self.rows = rows
        self.deleted = []

    def scalars(self, statement):
        # The service builds a SQLAlchemy select; for unit scope we return prepared rows.
        return FakeScalars(self.rows)

    def scalar(self, statement):
        return self.rows[0] if self.rows else None

    def add(self, obj):
        obj.id = 1
        self.rows.append(obj)

    def commit(self):
        return None

    def refresh(self, obj):
        return None

    def delete(self, obj):
        self.deleted.append(obj)


def test_create_memory_assigns_fields():
    db = FakeDB([])
    row = memory_service.create_memory(
        db,
        user_id="demo-user",
        content="Prefers morning meetings",
        memory_type="preference",
        source="conversation",
    )
    assert row.user_id == "demo-user"
    assert row.memory_type == "preference"
    assert row.content.startswith("Prefers")
