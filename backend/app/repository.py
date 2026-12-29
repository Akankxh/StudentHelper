"""Storage layer: routes depend on this interface, not on a database."""
import json
from typing import Protocol
from uuid import UUID, uuid4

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
        rid = doc.get("request_id")
        for aid, saved in self.docs.items():
            if rid and saved.get("request_id") == rid:  # a retry, not a new student
                return aid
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

    async def delete(self, assessment_id):
        return self.docs.pop(assessment_id, None) is not None

    async def ping(self):
        pass

    async def close(self):
        pass

class PostgresRepository:
    def __init__(self, pool):
        self._pool = pool

    @classmethod
    async def connect(cls, dsn: str, ssl: str):
        import asyncpg
        return cls(await asyncpg.create_pool(
            dsn, ssl=ssl, min_size=1, max_size=5, timeout=10, command_timeout=10,
            max_inactive_connection_lifetime=300, statement_cache_size=0))  # pooler-safe

    async def create(self, doc):
        async with self._pool.acquire(timeout=10) as conn, conn.transaction():
            school_id = await conn.fetchval(
                """insert into schools (name, city) values ($1, $2)
                   on conflict (lower(name), lower(city)) do update set name = schools.name
                   returning id""", doc["school_name"], doc["city"])
            fields = ("request_id", "mode", "target_stream", "parent_preferred_stream", "clarity_before",
                      "utm_campaign", "top_stream", "runner_up_stream", "watch_outs")
            aid = await conn.fetchval(
                """insert into assessments (school_id, scores, request_id, mode, target_stream,
                     parent_preferred_stream, clarity_before, utm_campaign, top_stream,
                     runner_up_stream, watch_outs)
                   values ($1, $2::jsonb, $3, $4, $5, $6, $7, $8, $9, $10, $11)
                   on conflict (request_id) do update set
                     school_id = excluded.school_id, scores = excluded.scores, mode = excluded.mode,
                     target_stream = excluded.target_stream,
                     parent_preferred_stream = excluded.parent_preferred_stream,
                     clarity_before = excluded.clarity_before, top_stream = excluded.top_stream,
                     runner_up_stream = excluded.runner_up_stream, watch_outs = excluded.watch_outs
                   returning id""",
                school_id, json.dumps(doc["scores"]), *(doc.get(f) for f in fields))
        return str(aid)

    async def update(self, assessment_id, data):
        try:
            uid = UUID(assessment_id)
        except ValueError:
            return False
        return await self._pool.fetchval(
            """update assessments set clarity_after = coalesce($2, clarity_after),
                 pdf_downloaded = coalesce($3, pdf_downloaded),
                 whatsapp_shared = coalesce($4, whatsapp_shared)
               where id = $1 returning id""",
            uid, data.get("clarity_after"), data.get("pdf_downloaded"), data.get("whatsapp_shared")) is not None

    async def delete(self, assessment_id):
        try:
            uid = UUID(assessment_id)
        except ValueError:
            return False
        return await self._pool.fetchval("delete from assessments where id = $1 returning id", uid) is not None

    async def count_open(self):
        await self._pool.execute(
            """insert into app_opens (day, opens) values ((now() at time zone 'Asia/Kolkata')::date, 1)
               on conflict (day) do update set opens = app_opens.opens + 1""")

    async def counters(self):
        return dict(await self._pool.fetchrow(
            """select (select count(*) from assessments) as total_assessed,
                      (select coalesce(sum(opens), 0)::bigint from app_opens) as app_opens"""))

    async def all(self):
        rows = await self._pool.fetch(
            """select s.name as school_name, a.top_stream, a.clarity_before, a.clarity_after,
                      a.pdf_downloaded, a.whatsapp_shared
               from assessments a join schools s on s.id = a.school_id""")
        return [dict(r) for r in rows]

    async def ping(self):
        await self._pool.fetchval("select 1", timeout=5)

    async def close(self):
        await self._pool.close()
