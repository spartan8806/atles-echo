# ATLES-ECHO Production Setup (Port 5001 Only)

## Overview

The backend now serves the built frontend on port 5001, perfect for Cloudflare tunnels!

## Quick Start

### Option 1: Production Mode (Recommended for Cloudflare)

```bash
cd d:\.atles\atles-echo
.\start_production.bat
```

This will:
1. Build the frontend (`npm run build`)
2. Start backend on port 5001
3. Serve frontend from backend

**Access**: `http://localhost:5001`

### Option 2: Development Mode (Separate Ports)

```bash
cd d:\.atles\atles-echo
.\start_echo.bat
```

This runs:
- Backend on port 5001
- Frontend dev server on port 3000 (with hot reload)

**Access**: `http://localhost:3000` (proxies to backend)

## Cloudflare Tunnel Configuration

Update your `config.yml`:

```yaml
tunnel: <YOUR-TUNNEL-ID>
credentials-file: C:\Users\<You>\.cloudflared\<TUNNEL-ID>.json

ingress:
  - hostname: echo.yourdomain.com
    service: http://localhost:5001
  - service: http_status:404
```

**That's it!** Everything (frontend + backend + WebSocket) runs on port 5001.

## How It Works

### Production Mode
```
Cloudflare Tunnel
  ↓
Port 5001 (Backend)
  ├── /api/* → API endpoints
  ├── /ws/* → WebSocket
  └── /* → Serve built frontend (index.html)
```

### Development Mode
```
Port 3000 (Frontend Dev) → Proxies to → Port 5001 (Backend)
```

## Building Frontend Manually

```bash
cd frontend
npm run build
```

This creates `frontend/dist/` which the backend serves.

## Updating Frontend

After making frontend changes:

```bash
cd frontend
npm run build
cd ..
```

Then restart the backend (Ctrl+C and re-run `start_production.bat`)

## Advantages

✅ **Single Port** - Everything on 5001  
✅ **Cloudflare Ready** - No CORS issues  
✅ **Simple Deployment** - One process  
✅ **WebSocket Works** - Same origin  
✅ **No Auth Required** - Direct access  

## Disadvantages

❌ **No Hot Reload** - Must rebuild for frontend changes  
❌ **Slower Development** - Use dev mode instead  

## Recommendation

- **Development**: Use `start_echo.bat` (separate ports, hot reload)
- **Production/Cloudflare**: Use `start_production.bat` (single port)

## Troubleshooting

### "Frontend not loading"
1. Make sure `frontend/dist/` exists
2. Run `npm run build` in frontend folder
3. Restart backend

### "API calls failing"
- Backend serves both frontend AND API on port 5001
- Check console for errors

### "WebSocket not connecting"
- Should auto-connect to same port (5001)
- Check browser console

## Manual Production Start

If you prefer manual control:

```bash
# Build frontend
cd frontend
npm run build

# Start backend
cd ..\backend
venv\Scripts\activate
python -m uvicorn main:app --host 0.0.0.0 --port 5001
```

Access at: `http://localhost:5001` 🚀

