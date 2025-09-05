from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
import time
from collections import defaultdict
import asyncio


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware"""
    
    def __init__(self, app, calls: int = 100, period: int = 60):
        super().__init__(app)
        self.calls = calls  # Number of calls allowed
        self.period = period  # Time period in seconds
        self.clients = defaultdict(list)  # Store client request times
        self.cleanup_task = None
        self._start_cleanup_task()
    
    def _start_cleanup_task(self):
        """Start background task to cleanup old entries"""
        async def cleanup():
            while True:
                await asyncio.sleep(self.period)
                current_time = time.time()
                
                # Remove entries older than the period
                for client_ip in list(self.clients.keys()):
                    self.clients[client_ip] = [
                        req_time for req_time in self.clients[client_ip]
                        if current_time - req_time < self.period
                    ]
                    
                    # Remove empty entries
                    if not self.clients[client_ip]:
                        del self.clients[client_ip]
        
        self.cleanup_task = asyncio.create_task(cleanup())
    
    def get_client_ip(self, request: Request) -> str:
        """Get client IP address"""
        # Check for forwarded headers first
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()
        
        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip
        
        # Fall back to client IP
        return request.client.host if request.client else "unknown"
    
    async def dispatch(self, request: Request, call_next):
        client_ip = self.get_client_ip(request)
        current_time = time.time()
        
        # Get client's request history
        client_requests = self.clients[client_ip]
        
        # Remove old requests outside the time window
        client_requests[:] = [
            req_time for req_time in client_requests
            if current_time - req_time < self.period
        ]
        
        # Check if rate limit exceeded
        if len(client_requests) >= self.calls:
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "message": f"Too many requests. Limit: {self.calls} per {self.period} seconds",
                    "retry_after": self.period
                },
                headers={"Retry-After": str(self.period)}
            )
        
        # Add current request time
        client_requests.append(current_time)
        
        # Process the request
        response = await call_next(request)
        
        # Add rate limit headers
        remaining = max(0, self.calls - len(client_requests))
        response.headers["X-RateLimit-Limit"] = str(self.calls)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        response.headers["X-RateLimit-Reset"] = str(int(current_time + self.period))
        
        return response
