"""Rate limiting utilities for API calls."""

import time
import asyncio
from typing import Dict, Optional
from dataclasses import dataclass
from collections import defaultdict, deque


@dataclass
class RateLimit:
    """Rate limit configuration."""
    requests_per_minute: int
    requests_per_hour: int = None
    requests_per_day: int = None


class RateLimiter:
    """Token bucket rate limiter."""
    
    def __init__(self, rate_limit: RateLimit):
        self.rate_limit = rate_limit
        self.requests_per_minute = rate_limit.requests_per_minute
        self.requests_per_hour = rate_limit.requests_per_hour or rate_limit.requests_per_minute * 60
        self.requests_per_day = rate_limit.requests_per_day or self.requests_per_hour * 24
        
        # Track requests with timestamps
        self.minute_requests = deque()
        self.hour_requests = deque()
        self.day_requests = deque()
        
        self._lock = asyncio.Lock()
    
    def _cleanup_old_requests(self, current_time: float):
        """Remove old requests from tracking."""
        # Remove requests older than 1 minute
        while self.minute_requests and current_time - self.minute_requests[0] > 60:
            self.minute_requests.popleft()
        
        # Remove requests older than 1 hour
        while self.hour_requests and current_time - self.hour_requests[0] > 3600:
            self.hour_requests.popleft()
        
        # Remove requests older than 1 day
        while self.day_requests and current_time - self.day_requests[0] > 86400:
            self.day_requests.popleft()
    
    async def acquire(self) -> bool:
        """Acquire permission to make a request."""
        async with self._lock:
            current_time = time.time()
            self._cleanup_old_requests(current_time)
            
            # Check if we can make a request
            if (len(self.minute_requests) >= self.requests_per_minute or
                len(self.hour_requests) >= self.requests_per_hour or
                len(self.day_requests) >= self.requests_per_day):
                return False
            
            # Record the request
            self.minute_requests.append(current_time)
            self.hour_requests.append(current_time)
            self.day_requests.append(current_time)
            
            return True
    
    async def wait_and_acquire(self) -> None:
        """Wait until we can make a request."""
        while not await self.acquire():
            await asyncio.sleep(1)  # Wait 1 second before trying again
    
    def get_wait_time(self) -> float:
        """Get estimated wait time in seconds."""
        current_time = time.time()
        self._cleanup_old_requests(current_time)
        
        wait_times = []
        
        # Check minute limit
        if len(self.minute_requests) >= self.requests_per_minute and self.minute_requests:
            oldest_minute = self.minute_requests[0]
            wait_times.append(60 - (current_time - oldest_minute))
        
        # Check hour limit
        if len(self.hour_requests) >= self.requests_per_hour and self.hour_requests:
            oldest_hour = self.hour_requests[0]
            wait_times.append(3600 - (current_time - oldest_hour))
        
        # Check day limit
        if len(self.day_requests) >= self.requests_per_day and self.day_requests:
            oldest_day = self.day_requests[0]
            wait_times.append(86400 - (current_time - oldest_day))
        
        return max(wait_times) if wait_times else 0


class MultiClientRateLimiter:
    """Rate limiter that manages multiple clients/keys."""
    
    def __init__(self, default_rate_limit: RateLimit):
        self.default_rate_limit = default_rate_limit
        self.limiters: Dict[str, RateLimiter] = {}
        self.custom_limits: Dict[str, RateLimit] = {}
    
    def set_custom_limit(self, client_id: str, rate_limit: RateLimit):
        """Set custom rate limit for a specific client."""
        self.custom_limits[client_id] = rate_limit
        # Remove existing limiter to force recreation with new limits
        if client_id in self.limiters:
            del self.limiters[client_id]
    
    def get_limiter(self, client_id: str) -> RateLimiter:
        """Get or create rate limiter for a client."""
        if client_id not in self.limiters:
            rate_limit = self.custom_limits.get(client_id, self.default_rate_limit)
            self.limiters[client_id] = RateLimiter(rate_limit)
        return self.limiters[client_id]
    
    async def acquire(self, client_id: str) -> bool:
        """Acquire permission for a client."""
        limiter = self.get_limiter(client_id)
        return await limiter.acquire()
    
    async def wait_and_acquire(self, client_id: str) -> None:
        """Wait and acquire permission for a client."""
        limiter = self.get_limiter(client_id)
        await limiter.wait_and_acquire()
    
    def get_wait_time(self, client_id: str) -> float:
        """Get wait time for a client."""
        limiter = self.get_limiter(client_id)
        return limiter.get_wait_time()


# Pre-configured rate limiters for common services
GEMINI_RATE_LIMIT = RateLimit(
    requests_per_minute=60,
    requests_per_hour=1000,
    requests_per_day=10000
)

OPENAI_RATE_LIMIT = RateLimit(
    requests_per_minute=60,
    requests_per_hour=3000,
    requests_per_day=10000
)

CLAUDE_RATE_LIMIT = RateLimit(
    requests_per_minute=50,
    requests_per_hour=1000,
    requests_per_day=5000
)