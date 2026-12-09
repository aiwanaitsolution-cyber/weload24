import asyncio
import os
import statistics
import time

import httpx


async def main() -> None:
    base = os.getenv("WELOAD24_API_URL", "http://127.0.0.1:8000/api/v1")
    concurrency = int(os.getenv("WELOAD24_LOAD_CONCURRENCY", "20"))
    requests_per_worker = int(os.getenv("WELOAD24_LOAD_REQUESTS", "25"))
    latencies: list[float] = []
    failures = 0

    async def worker() -> None:
        nonlocal failures
        async with httpx.AsyncClient(timeout=10) as client:
            for _ in range(requests_per_worker):
                started = time.perf_counter()
                response = await client.get(f"{base}/health")
                latencies.append((time.perf_counter() - started) * 1000)
                if response.status_code != 200:
                    failures += 1

    await asyncio.gather(*(worker() for _ in range(concurrency)))
    print({"requests": len(latencies), "failures": failures, "p50_ms": round(statistics.median(latencies), 2), "p95_ms": round(sorted(latencies)[int(len(latencies) * .95) - 1], 2)})


if __name__ == "__main__":
    asyncio.run(main())
