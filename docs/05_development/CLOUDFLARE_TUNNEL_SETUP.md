# Cloudflare Tunnel Setup for ATLES-ECHO

## Overview

ATLES-ECHO now supports secure remote access via Cloudflare Tunnel on **port 5001** with automatic authentication for non-localhost connections.

## Security Features

✅ **Automatic Auth Detection** - Login required ONLY for remote access  
✅ **Session Management** - 24-hour sessions with secure cookies  
✅ **Localhost Bypass** - No login needed when accessing locally  
✅ **Password Protection** - SHA-256 hashed password storage  

## Quick Setup

### 1. Set Your Password

**IMPORTANT**: Change the default password!

Edit `d:\.atles\atles-echo\backend\config.py`:

```python
ADMIN_PASSWORD: str = "your-secure-password-here"
```

Or set via environment variable (recommended):
```bash
set ADMIN_PASSWORD=your-secure-password-here
```

### 2. Install Cloudflare Tunnel

```bash
# Download cloudflared
# Windows: https://developers.cloudflare.com/cloudflare-one/connections/connect-apps/install-and-setup/installation/
winget install --id Cloudflare.cloudflared
```

### 3. Login to Cloudflare

```bash
cloudflared tunnel login
```

This will open your browser to authenticate.

### 4. Create a Tunnel

```bash
cloudflared tunnel create atles-echo
```

Save the tunnel ID that's generated.

### 5. Configure the Tunnel

Create `config.yml` in `C:\Users\<YourUser>\.cloudflared\`:

```yaml
tunnel: <YOUR-TUNNEL-ID>
credentials-file: C:\Users\<YourUser>\.cloudflared\<TUNNEL-ID>.json

ingress:
  - hostname: echo.yourdomain.com
    service: http://localhost:5001
  - service: http_status:404
```

### 6. Route Your Tunnel

```bash
cloudflared tunnel route dns atles-echo echo.yourdomain.com
```

### 7. Run the Tunnel

```bash
cloudflared tunnel run atles-echo
```

Or install as a service:
```bash
cloudflared service install
```

## Usage

### Local Access (No Login Required)
```
http://localhost:3000
```
- Automatically bypasses authentication
- Full access to all features

### Remote Access (Login Required)
```
https://echo.yourdomain.com
```
- Shows login page
- Enter password configured in step 1
- 24-hour session

## Configuration Details

### Backend Port: 5001
The backend now runs on port 5001 instead of 8000 for Cloudflare tunnel compatibility.

### Frontend Proxy
The frontend (port 3000) automatically proxies API requests to the backend:
- Localhost: `http://localhost:5001`
- Remote: Uses the same domain (Cloudflare handles routing)

### WebSocket Support
WebSockets automatically upgrade:
- Localhost: `ws://localhost:5001/ws/events`
- Remote: `wss://echo.yourdomain.com/ws/events`

## Security Best Practices

1. **Change the Default Password**
   ```python
   # In config.py or .env
   ADMIN_PASSWORD=<strong-unique-password>
   ```

2. **Use Environment Variables**
   ```bash
   # Don't commit passwords to git!
   echo ADMIN_PASSWORD=my-secret > .env
   ```

3. **Enable HTTPS Only** (Cloudflare handles this automatically)

4. **Monitor Access Logs**
   ```bash
   # Check who's connecting
   tail -f data/logs/access.log
   ```

5. **Rotate Sessions**
   - Sessions expire after 24 hours
   - Users must re-login
   - Restart backend to invalidate all sessions

## Troubleshooting

### "Connection Refused"
- Check backend is running: `http://localhost:5001/api/system/health`
- Verify port 5001 is not blocked by firewall

### "Invalid Password"
- Verify password in `config.py` matches what you're entering
- Check for typos or extra spaces

### WebSocket Not Connecting
- Ensure Cloudflare Tunnel config includes WebSocket support
- Check browser console for connection errors

### Login Page Shows on Localhost
- Verify you're accessing via `localhost` or `127.0.0.1`
- Check `/api/auth/status` endpoint

## Advanced Configuration

### Custom Session Duration

Edit `backend/auth.py`:
```python
SESSION_DURATION = 48 * 60 * 60  # 48 hours
```

### Multiple Users (Future Enhancement)

Currently single-user. For multi-user:
1. Add user database
2. Update `verify_password()` to check user-specific hashes
3. Add user management endpoints

### IP Whitelisting

Add to `auth.py`:
```python
WHITELIST_IPS = ["1.2.3.4", "5.6.7.8"]

def is_whitelisted(request: Request) -> bool:
    client_ip = request.client.host
    return client_ip in WHITELIST_IPS
```

## Testing

### Test Localhost Bypass
```bash
curl http://localhost:5001/api/auth/status
# Should return: {"authenticated": true, "is_localhost": true}
```

### Test Remote Auth
```bash
curl -H "X-Forwarded-For: 1.2.3.4" http://localhost:5001/api/auth/status
# Should return: {"authenticated": false, "is_localhost": false}
```

### Test Login
```bash
curl -X POST "http://localhost:5001/api/auth/login?password=your-password"
# Should return session cookie
```

## Running with Cloudflare Tunnel

### Start ATLES-ECHO
```bash
cd d:\.atles\atles-echo
.\start_echo.bat
```

### Start Cloudflare Tunnel
```bash
cloudflared tunnel run atles-echo
```

### Access
- Local: `http://localhost:3000` (no login)
- Remote: `https://echo.yourdomain.com` (login required)

## Notes

- Sessions stored in memory (restart clears all sessions)
- Consider Redis for production session storage
- Cloudflare provides DDoS protection automatically
- SSL/TLS handled by Cloudflare (no cert config needed)

## Support

If you encounter issues:
1. Check backend logs in `data/logs/`
2. Verify Cloudflare Tunnel is running
3. Test localhost access first
4. Check browser console for errors

Enjoy secure remote access to your ATLES-ECHO instance! 🚀

