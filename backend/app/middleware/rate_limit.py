import time
from collections import defaultdict, deque

from fastapi import Request, status

from app.core.exceptions import AppException


class InMemoryRateLimiter:
    """Simple sliding-window rate limiter for sensitive endpoints like login."""

    def __init__(self, max_requests: int = 5, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._requests: dict[str, deque[float]] = defaultdict(deque)

    async def __call__(self, request: Request) -> None:
        client_ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        bucket = self._requests[client_ip]

        while bucket and now - bucket[0] > self.window_seconds:
            bucket.popleft()

        if len(bucket) >= self.max_requests:
            raise AppException(
                message="Too many login attempts. Please try again later.",
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                error_code="RATE_LIMIT_EXCEEDED",
            )

        bucket.append(now)


login_rate_limiter = InMemoryRateLimiter(max_requests=5, window_seconds=60)
