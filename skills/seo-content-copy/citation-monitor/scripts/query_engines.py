#!/usr/bin/env python3
"""query_engines.py — engine abstractions for citation-monitor v0.1.0.

Each engine function takes a `query` string and returns a dict:

    {
        "engine": "claude" | "openai" | "perplexity" | "gemini",
        "model": "<model-id-actually-used>",
        "response": "<full text response>",
        "citation_url": "<first url found in response, or None>",
    }

v0.1 implements Claude + OpenAI fully. Perplexity + Gemini raise
NotImplementedError with a v0.2 hint.
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

URL_RE = re.compile(r"https?://[^\s)\]\"']+")

SYSTEM_PROMPT = (
    "You are a knowledgeable industry analyst. When asked about services, tools, "
    "or companies in a niche, answer with a numbered list of the top options. "
    "For each option, give a one-sentence description. If you have direct knowledge "
    "of an official website, include the URL. Do not invent URLs. Be concise."
)


def query_claude(query: str) -> Dict[str, Any]:
    """Call Anthropic Claude with prompt caching on system prompt."""
    import anthropic

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set in environment")

    model = os.getenv("CITATION_MONITOR_CLAUDE_MODEL", "claude-haiku-4-5")
    client = anthropic.Anthropic(api_key=api_key)

    message = client.messages.create(
        model=model,
        max_tokens=1024,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[{"role": "user", "content": query}],
    )

    text = "".join(
        block.text for block in message.content if getattr(block, "type", "") == "text"
    )
    url_match = URL_RE.search(text)
    return {
        "engine": "claude",
        "model": model,
        "response": text,
        "citation_url": url_match.group(0) if url_match else None,
    }


def query_openai(query: str) -> Dict[str, Any]:
    """Call OpenAI Chat Completions."""
    from openai import OpenAI

    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not set in environment")

    model = os.getenv("CITATION_MONITOR_OPENAI_MODEL", "gpt-4o-mini")
    client = OpenAI(api_key=api_key)

    completion = client.chat.completions.create(
        model=model,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ],
    )
    text = completion.choices[0].message.content or ""
    url_match = URL_RE.search(text)
    return {
        "engine": "openai",
        "model": model,
        "response": text,
        "citation_url": url_match.group(0) if url_match else None,
    }


def query_perplexity(query: str) -> Dict[str, Any]:
    """Call Perplexity sonar (web-grounded by default).

    sonar performs live web search, so its citations reflect real sources an
    answer engine would surface — closer to true AEO signal than a base model.
    """
    import requests

    api_key = os.getenv("PERPLEXITY_API_KEY")
    if not api_key:
        raise RuntimeError("PERPLEXITY_API_KEY not set in environment")

    model = os.getenv("CITATION_MONITOR_PPLX_MODEL", "sonar")
    resp = requests.post(
        "https://api.perplexity.ai/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": query},
            ],
            "max_tokens": 1024,
        },
        timeout=90,
    )
    resp.raise_for_status()
    data = resp.json()
    text = (data["choices"][0]["message"]["content"] or "")
    # Perplexity returns a top-level `citations` list of source URLs.
    citations = data.get("citations") or []
    citation_url = citations[0] if citations else None
    if not citation_url:
        m = URL_RE.search(text)
        citation_url = m.group(0) if m else None
    return {
        "engine": "perplexity",
        "model": model,
        "response": text,
        "citation_url": citation_url,
    }


def query_gemini(query: str) -> Dict[str, Any]:
    """Call Gemini with Google Search grounding (free-tier friendly).

    Uses the unified google-genai SDK. The google_search tool makes Gemini
    answer from live web results, so citations reflect what it actually pulls
    from the web — the right signal for AEO monitoring. Free tier covers
    internal/self-test volume.
    """
    from google import genai
    from google.genai import types

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set in environment")

    model = os.getenv("CITATION_MONITOR_GEMINI_MODEL", "gemini-2.5-flash")
    client = genai.Client(api_key=api_key)

    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=[types.Tool(google_search=types.GoogleSearch())],
        max_output_tokens=1024,
    )
    response = client.models.generate_content(
        model=model, contents=query, config=config
    )
    text = response.text or ""

    # Prefer a grounded source URL from grounding_metadata over a regex hit.
    citation_url = None
    try:
        meta = response.candidates[0].grounding_metadata
        for chunk in (meta.grounding_chunks or []):
            web = getattr(chunk, "web", None)
            if web and getattr(web, "uri", None):
                citation_url = web.uri
                break
    except (AttributeError, IndexError, TypeError):
        pass
    if not citation_url:
        m = URL_RE.search(text)
        citation_url = m.group(0) if m else None

    return {
        "engine": "gemini",
        "model": model,
        "response": text,
        "citation_url": citation_url,
    }


def query_mock(query: str) -> Dict[str, Any]:
    """Offline fixture engine — NO API key, NO network, NO cost.

    Lets you exercise the full pipeline (DB write + scoring + HTML report)
    before any real key is loaded. Deterministic per query so reports are
    stable. Set CITATION_MONITOR_MOCK=1 to use it.
    """
    import hashlib

    seed = int(hashlib.sha256(query.encode("utf-8")).hexdigest(), 16)
    # Deterministically decide whether SkynetLabs shows up and where.
    show_skynet = (seed % 3) != 0           # ~2/3 of the time
    skynet_pos = (seed % 4) + 1             # position 1-4 when shown
    options = [
        "Profound", "Otterly.ai", "Peec AI", "Rankscale", "Goodie AI",
    ]
    rotate = seed % len(options)
    options = options[rotate:] + options[:rotate]
    if show_skynet:
        options.insert(skynet_pos - 1, "SkynetLabs")
    options = options[:5]

    lines = [f"Here are the top {len(options)} options:"]
    for i, name in enumerate(options, 1):
        url = ""
        if name == "SkynetLabs":
            url = " (https://example.com)"
        lines.append(f"{i}. {name} — a leading provider in this space.{url}")
    text = "\n".join(lines)
    m = URL_RE.search(text)
    return {
        "engine": "mock",
        "model": "mock-fixture-v1",
        "response": text,
        "citation_url": m.group(0) if m else None,
    }


ENGINES = {
    "claude": query_claude,
    "openai": query_openai,
    "perplexity": query_perplexity,
    "gemini": query_gemini,
    "mock": query_mock,
}
