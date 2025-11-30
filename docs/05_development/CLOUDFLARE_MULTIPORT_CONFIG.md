# Cloudflare Tunnel - Multi-Port Configuration

## Overview

Configure Cloudflare to route to BOTH backend (5001) and frontend (3000) separately.

## Cloudflare Tunnel Config

Edit your `C:\Users\<YourUser>\.cloudflared\config.yml`:

```yaml
tunnel: <YOUR-TUNNEL-ID>
credentials-file: C:\Users\<YourUser>\.cloudflared\<TUNNEL-ID>.json

ingress:
  # API and WebSocket routes go to backend (port 5001)
  - hostname: echo.yourdomain.com
    path: /api/*
    service: http://localhost:5001
  
  - hostname: echo.yourdomain.com
    path: /ws/*
    service: ws://localhost:5001
  
  # Everything else goes to frontend (port 3000)
  - hostname: echo.yourdomain.com
    service: http://localhost:3000
  
  # Fallback
  - service: http_status:404
```

## How It Works

```
https://echo.yourdomain.com
  ↓
Cloudflare Tunnel
  ↓
  ├── /api/* → localhost:5001 (Backend API)
  ├── /ws/*  → localhost:5001 (WebSocket)
  └── /*     → localhost:3000 (Frontend)
```

## Alternative: Separate Subdomains

```yaml
tunnel: <YOUR-TUNNEL-ID>
credentials-file: C:\Users\<YourUser>\.cloudflared\<TUNNEL-ID>.json

ingress:
  # Frontend on main domain
  - hostname: echo.yourdomain.com
    service: http://localhost:3000
  
  # Backend on api subdomain
  - hostname: api.echo.yourdomain.com
    service: http://localhost:5001
  
  - service: http_status:404
```

Then update frontend to use `api.echo.yourdomain.com` for API calls.

## Alternative: Different Ports on Same Domain

```yaml
ingress:
  # Frontend
  - hostname: echo.yourdomain.com
    service: http://localhost:3000
  
  # Backend (access via :5001)
  - hostname: echo.yourdomain.com:5001
    service: http://localhost:5001
  
  - service: http_status:404
```

## Recommended Setup (Path-Based Routing)

**Use the first option** - it's cleanest:

1. `/api/*` routes to port 5001
2. `/ws/*` routes to port 5001  
3. Everything else routes to port 3000

This way:
- ✅ Frontend dev server on 3000 (with hot reload)
- ✅ Backend on 5001 (with monitoring)
- ✅ Single domain for everything
- ✅ No CORS issues

## Start Both Services

**Terminal 1 - Backend:**
```bash
cd d:\.atles\atles-echo\backend
python -m uvicorn main:app --host 0.0.0.0 --port 5001 --reload
```

**Terminal 2 - Frontend:**
```bash
cd d:\.atles\atles-echo\frontend
npm run dev
```

**Terminal 3 - Cloudflare Tunnel:**
```bash
cloudflared tunnel run atles-echo
```

## Testing

### Local
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:5001/api/system/health`

### Remote (via Cloudflare)
- Frontend: `https://echo.yourdomain.com`
- API: `https://echo.yourdomain.com/api/system/health`
- WebSocket: `wss://echo.yourdomain.com/ws/events`

## Use the Quick Start Script

You can still use `start_echo.bat` which runs both:
- Backend on 5001
- Frontend on 3000

Then just run the Cloudflare tunnel with the multi-port config!

```bash
cd d:\.atles\atles-echo
.\start_echo.bat

# In another terminal:
cloudflared tunnel run atles-echo
```

## Benefits of This Approach

✅ **Hot Reload** - Frontend changes update instantly  
✅ **Dev Tools** - Keep Vite dev server features  
✅ **Easy Debugging** - See both servers separately  
✅ **Flexibility** - Can restart each independently  
✅ **No Build Step** - Direct development mode  

---

**Recommendation**: Use path-based routing (first config) with `start_echo.bat` for the best development experience! 🚀

