from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response, JSONResponse
import time


class SecurityMiddleware(BaseHTTPMiddleware):
    """Security middleware for adding security headers and basic protection"""
    
    def __init__(self, app):
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next):
        # Basic security checks
        if await self.is_blocked_request(request):
            return JSONResponse(
                status_code=403,
                content={"error": "Forbidden", "message": "Request blocked by security policy"}
            )
        
        # Process request
        response = await call_next(request)
        
        # Add security headers
        self.add_security_headers(response)
        
        return response
    
    async def is_blocked_request(self, request: Request) -> bool:
        """Check if request should be blocked"""
        
        # Check for malicious patterns in URL
        url_path = str(request.url.path).lower()
        
        # Block common attack patterns
        malicious_patterns = [
            '../', '..\\', '.env', 'wp-admin', 'admin.php',
            'phpmyadmin', 'eval(', '<script', 'javascript:',
            'union select', 'drop table', 'insert into'
        ]
        
        for pattern in malicious_patterns:
            if pattern in url_path:
                return True
        
        # Check request size (basic DoS protection)
        content_length = request.headers.get('content-length')
        if content_length and int(content_length) > 10 * 1024 * 1024:  # 10MB limit
            return True
        
        # Check for suspicious headers
        user_agent = request.headers.get('user-agent', '').lower()
        if not user_agent or any(bot in user_agent for bot in ['bot', 'crawler', 'spider']):
            # Allow legitimate bots but block empty user agents
            if not user_agent:
                return True
        
        return False
    
    def add_security_headers(self, response: Response):
        """Add security headers to response"""
        
        # Prevent XSS attacks
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        
        # HSTS (HTTP Strict Transport Security)
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        
        # Content Security Policy
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; "
            "connect-src 'self'"
        )
        
        # Referrer Policy
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Feature Policy / Permissions Policy
        response.headers["Permissions-Policy"] = (
            "geolocation=(), "
            "microphone=(), "
            "camera=(), "
            "payment=(), "
            "usb=(), "
            "magnetometer=(), "
            "gyroscope=(), "
            "speaker=()"
        )
        
        # Hide server information
        response.headers["Server"] = "Gaea eKYC"
        
        # Remove potentially sensitive headers
        if "X-Powered-By" in response.headers:
            del response.headers["X-Powered-By"]
