"""Storage layer: routes depend on this interface, not on Firestore."""
from typing import Protocol
from uuid import uuid4

class Repository(Protocol):
    async def create(self, doc: dict) -> str: ...
    async def update(self, assessment_id: str, data: dict) -> bool: ...
    async def count_open(self) -> None: ...
    async def counters(self) -> dict: ...
    async def all(self) -> list[dict]: ...

class MemoryRepository:
    def __init__(self):
        self.docs: dict[str, dict] = {}
        self.stats = {"total_assessed": 0, "app_opens": 0}

    async def create(self, doc):
        aid = uuid4().hex
        self.docs[aid] = doc
        self.stats["total_assessed"] += 1
        return aid

    async def update(self, assessment_id, data):
        if assessment_id not in self.docs:
            return False
        self.docs[assessment_id].update(data)
        return True

    async def count_open(self):
        self.stats["app_opens"] += 1

    async def counters(self):
        return dict(self.stats)

    async def all(self):
        return list(self.docs.values())

class FirestoreRepository:
    def __init__(self):
        from google.cloud import firestore
        self._fs = firestore
        self._db = firestore.AsyncClient()
        self._assessments = self._db.collection("assessments")
        self._stats = self._db.document("stats/global")

    async def create(self, doc):
        ref = self._assessments.document()
        batch = self._db.batch()
        batch.set(ref, doc)
        batch.set(self._stats, {"total_assessed": self._fs.Increment(1)}, merge=True)
        await batch.commit()
        return ref.id

    async def update(self, assessment_id, data):
        from google.api_core.exceptions import NotFound
        try:
            await self._assessments.document(assessment_id).update(data)
        except NotFound:
            return False
        return True

    async def count_open(self):
        await self._stats.set({"app_opens": self._fs.Increment(1)}, merge=True)

    async def counters(self):
        return (await self._stats.get()).to_dict() or {}

    async def all(self):
        return [d.to_dict() async for d in self._assessments.stream()]
