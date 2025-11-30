"""Authentication middleware for ATLES-ECHO"""
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from typing import Optional
import secrets
import time
from datetime import datetime, timedelta
import hashlib

# Simple in-memory session storage (use Redis in production)
sessions = {}
SESSION_DURATION = 24 * 60 * 60  # 24 hours

# Configure your password here (change this!)
ADMIN_PASSWORD_HASH = hashlib.sha256(b"change-this-password").hexdigest()


def hash_password(password: str) -> str:
    """Hash a password"""
    return hashlib.sha256(password.encode()).hexdigest()


def is_localhost(request: Request) -> bool:
    """Check if request is from localhost"""
    client_host = request.client.host if request.client else None
    
    # Check if client is localhost/127.0.0.1
    if client_host in ["127.0.0.1", "::1", "localhost"]:
        return True
    
    # Check X-Forwarded-For header (for proxies)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # Get first IP in chain
        first_ip = forwarded_for.split(",")[0].strip()
        if first_ip in ["127.0.0.1", "::1", "localhost"]:
            return True
    
    return False


def create_session(user_id: str = "admin") -> str:
    """Create a new session"""
    token = secrets.token_urlsafe(32)
    sessions[token] = {
        "user_id": user_id,
        "created_at": time.time(),
        "expires_at": time.time() + SESSION_DURATION
    }
    return token


def validate_session(token: Optional[str]) -> bool:
    """Validate a session token"""
    if not token:
        return False
    
    session = sessions.get(token)
    if not session:
        return False
    
    # Check if expired
    if time.time() > session["expires_at"]:
        del sessions[token]
        return False
    
    return True


def cleanup_expired_sessions():
    """Remove expired sessions"""
    now = time.time()
    expired = [token for token, session in sessions.items() 
               if now > session["expires_at"]]
    for token in expired:
        del sessions[token]


async def require_auth(request: Request):
    """Middleware to require authentication for non-localhost requests"""
    
    # Allow OPTIONS requests (CORS preflight)
    if request.method == "OPTIONS":
        return
    
    # Skip auth for localhost
    if is_localhost(request):
        return
    
    # Check for session token in cookie or header
    token = request.cookies.get("echo_session")
    if not token:
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
    
    # Validate session
    if not validate_session(token):
        # Allow login endpoint
        if request.url.path == "/api/auth/login":
            return
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    
    # Clean up old sessions periodically
    if secrets.randbelow(100) < 5:  # 5% chance
        cleanup_expired_sessions()


def verify_password(password: str) -> bool:
    """Verify password against stored hash"""
    return hash_password(password) == ADMIN_PASSWORD_HASH


def set_password(new_password: str):
    """Set a new password (for initial setup)"""
    global ADMIN_PASSWORD_HASH
    ADMIN_PASSWORD_HASH = hash_password(new_password)
    print(f"Password hash: {ADMIN_PASSWORD_HASH}")
    print("Add this to your .env file as ADMIN_PASSWORD_HASH")

