"""External lookups. Queries contain only a stream name, never student data."""
import asyncio, logging, time
from urllib.parse import urlparse
import httpx
from app.config import Settings

log = logging.getLogger("app.tools")
LABELS = {"PCM": "Science PCM", "PCB": "Science PCB", "COMM_MATH": "Commerce with Maths",
          "COMM_NOMATH": "Commerce without Maths", "HUMANITIES": "Humanities"}

async def youtube(client: httpx.AsyncClient, key: str, stream: str) -> list[dict]:
    r = await client.get("https://www.googleapis.com/youtube/v3/search", headers={"X-Goog-Api-Key": key},
        params={"part": "snippet", "type": "video", "safeSearch": "strict", "maxResults": 3,
                "q": f"{LABELS[stream]} after class 10 CBSE career guidance"})
    r.raise_for_status()
    return [{"source": "YouTube", "title": i["snippet"]["title"],
             "url": f"https://www.youtube.com/watch?v={i['id']['videoId']}"} for i in r.json().get("items", [])]

NEWS_SITES = ("thehindu.com", "indianexpress.com", "hindustantimes.com",
              "timesofindia.indiatimes.com", "ndtv.com", "nta.ac.in", "cbseacademic.nic.in")
TOPICS = {"PCM": ("JEE Main engineering admission", ("jee", "engineering", "iit")),
          "PCB": ("NEET UG medical admission", ("neet", "medical", "mbbs"))}
UNWANTED = ("suicide", "death", "arrest", "scam", "leak", "assault", "protest")

def is_relevant(item: dict, keywords: tuple) -> bool:
    url, title = urlparse(item.get("url", "")), item.get("title", "").lower()
    host = url.hostname or ""
    return (url.scheme == "https" and any(host == d or host.endswith("." + d) for d in NEWS_SITES)
            and any(k in title for k in keywords) and not any(w in title for w in UNWANTED))

async def news(client: httpx.AsyncClient, key: str, stream: str) -> list[dict]:
    query, keywords = TOPICS[stream]
    r = await client.post("https://api.tavily.com/search", headers={"Authorization": f"Bearer {key}"},
        json={"query": f"latest {query} news", "topic": "news", "time_range": "month",
              "max_results": 10, "include_domains": list(NEWS_SITES)})
    r.raise_for_status()
    items = [i for i in r.json().get("results", []) if is_relevant(i, keywords)]
    return [{"source": "News", "title": i["title"], "url": i["url"],
             "published": i.get("published_date")} for i in items[:3]]

EXAM_SITES = ["jeemain.nta.nic.in", "jeeadv.ac.in", "bitsadmission.com", "neet.nta.nic.in",
              "iiseradmission.in", "nta.ac.in", "allen.in"]
EXAM_QUERIES = {"PCM": "engineering and science entrance exams after class 12 PCM India JEE BITSAT IAT",
                "PCB": "medical and life science entrance exams after class 12 PCB India NEET IAT"}

async def exams(client: httpx.AsyncClient, key: str, stream: str) -> list[dict]:
    r = await client.post("https://api.tavily.com/search", headers={"Authorization": f"Bearer {key}"},
        json={"query": EXAM_QUERIES[stream], "max_results": 4, "include_domains": EXAM_SITES})
    r.raise_for_status()
    return [{"title": i["title"], "url": i["url"], "text": i.get("content", "")[:500]}
            for i in r.json().get("results", [])]

async def safely(job) -> list[dict]:
    try:
        return await job
    except Exception as exc:
        log.warning("Resource lookup failed: %s", type(exc).__name__)
        return []

CACHE_SECONDS = 86_400  # searches depend only on the stream, so reuse them for a day

def make_search(settings: Settings):
    cache: dict[str, tuple[float, dict]] = {}

    async def search(top: str) -> dict:
        saved = cache.get(top)
        if saved and time.monotonic() - saved[0] < CACHE_SECONDS:
            return saved[1]
        tavily = settings.tavily_api_key.get_secret_value()
        yt = settings.youtube_api_key.get_secret_value()
        empty = lambda: asyncio.sleep(0, result=[])
        async with httpx.AsyncClient(timeout=5) as client:
            pcm, pcb, news_pcm, news_pcb, videos = await asyncio.gather(*(safely(job) for job in (
                exams(client, tavily, "PCM") if tavily else empty(),
                exams(client, tavily, "PCB") if tavily else empty(),
                news(client, tavily, "PCM") if tavily else empty(),
                news(client, tavily, "PCB") if tavily else empty(),
                youtube(client, yt, top) if yt else empty())))
        found = {"links": news_pcm[:2] + news_pcb[:2] + videos, "exam_sources": {"PCM": pcm, "PCB": pcb}}
        if pcm and pcb:  # never cache a failed lookup
            cache[top] = (time.monotonic(), found)
        return found
    return search
