import asyncio

from app.agents.llm import with_fallback

def test_backup_used_then_primary_retried():
    now, calls = [0.0], []

    async def primary(schema, system, user):
        calls.append("primary")
        raise RuntimeError("rate limited")

    async def backup(schema, system, user):
        calls.append("backup")
        return "ok"

    llm = with_fallback(primary, backup, clock=lambda: now[0])
    for t in (0, 30, 61):
        now[0] = t
        assert asyncio.run(llm(None, "", "")) == "ok"
    assert calls == ["primary", "backup", "backup", "primary", "backup"]

def test_backup_retries_one_bad_reply():
    replies = [ValueError("bad json"), "ok"]

    async def primary(schema, system, user):
        raise RuntimeError("rate limited")

    async def backup(schema, system, user):
        reply = replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return reply

    assert asyncio.run(with_fallback(primary, backup)(None, "", "")) == "ok"
