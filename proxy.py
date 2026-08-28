#!/usr/bin/env python3
"""
phaz-cache — Semantic caching proxy for LLM APIs

Usage:
    export OPENAI_API_KEY="sk-..."
    export UPSTASH_REDIS_URL="your_redis_url"
    python proxy.py
"""

import os
import hashlib
import json
import time
from typing import Optional
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
import httpx
import redis.asyncio as redis
from pydantic import BaseModel

app = FastAPI(title="phaz-cache")

# Config
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
UPSTASH_REDIS_URL = os.getenv("UPSTASH_REDIS_URL")
CACHE_TTL = int(os.getenv("CACHE_TTL", "86400"))  # 24h
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.95"))

# Simple in-memory cache (replace with Redis + vectors in production)
cache = {}
stats = {"hits": 0, "misses": 0, "total_time": 0}


def hash_request(body: dict) -> str:
    """Create deterministic hash of request body"""
    content = json.dumps(body, sort_keys=True)
    return hashlib.sha256(content.encode()).hexdigest()[:16]


async def get_cached(key: str) -> Optional[dict]:
    """Get from cache"""
    return cache.get(key)


async def set_cached(key: str, value: dict):
    """Set cache"""
    cache[key] = {
        "response": value,
        "timestamp": time.time()
    }


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "cache_size": len(cache),
        "stats": stats,
        "hit_rate": f"{stats['hits']/(stats['hits']+stats['misses'])*100:.1f}%" if (stats['hits']+stats['misses']) > 0 else "0%"
    }


@app.post("/v1/chat/completions")
async def chat_completions(request: Request):
    start = time.time()
    body = await request.json()
    req_hash = hash_request(body)
    
    # Check cache
    cached = await get_cached(req_hash)
    if cached:
        stats["hits"] += 1
        stats["total_time"] += time.time() - start
        return JSONResponse(content=cached["response"])
    
    # Forward to OpenAI
    stats["misses"] += 1
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json"
    }
    
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(
            "https://api.openai.com/v1/chat/completions",
            json=body,
            headers=headers
        )
    
    if resp.status_code != 200:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    
    response_data = resp.json()
    await set_cached(req_hash, response_data)
    
    elapsed = time.time() - start
    stats["total_time"] += elapsed
    
    return JSONResponse(content=response_data)


@app.get("/stats")
async def get_stats():
    hit_rate = stats['hits']/(stats['hits']+stats['misses'])*100 if (stats['hits']+stats['misses']) > 0 else 0
    return {
        "total_requests": stats['hits'] + stats['misses'],
        "cache_hits": stats['hits'],
        "cache_misses": stats['misses'],
        "hit_rate_percent": round(hit_rate, 2),
        "avg_response_time_ms": round((stats['total_time'] / max(1, stats['hits']+stats['misses'])) * 1000, 2),
        "cache_size": len(cache)
    }


if __name__ == "__main__":
    import uvicorn
    print("🚀 phaz-cache starting on http://localhost:8080")
    print(f"   Cache TTL: {CACHE_TTL}s")
    print(f"   Threshold: {SIMILARITY_THRESHOLD}")
    uvicorn.run(app, host="0.0.0.0", port=8080)
