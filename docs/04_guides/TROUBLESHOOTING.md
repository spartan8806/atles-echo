# ATLES-ECHO Troubleshooting Steps

## Current Status
✅ Stats API working (180 embeddings, 438 knowledge items)  
❌ WebSocket disconnecting repeatedly (code 1006)  
❌ Recent Events not showing  
❌ Backend may have crashed

## What's Happening
The WebSocket connects initially, then disconnects around timestamp 1764475878. This suggests:
1. Backend process crashed
2. Or backend is stuck/frozen
3. Or port 8000 became unavailable

## Steps to Fix

### 1. Check if Backend is Running
Open a PowerShell terminal and run:
```powershell
Test-NetConnection -ComputerName localhost -Port 8000
```

If `TcpTestSucceeded: False`, the backend is NOT running.

### 2. Find and Kill Any Stuck Processes
```powershell
Get-Process python | Where-Object {$_.CommandLine -like "*uvicorn*"} | Stop-Process -Force
```

### 3. Start Backend Manually (Recommended for Debugging)
```powershell
cd d:\.atles\atles-echo\backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**Keep this terminal visible** so you can see:
- "Broadcasting event:" messages
- "✅ Sent" messages  
- Any error messages

### 4. In Another Terminal, Start Frontend
```powershell
cd d:\.atles\atles-echo\frontend
npm run dev
```

### 5. Check for Broadcasts
Once both are running:
1. Wait 30 seconds (for screen capture)
2. Switch apps (to trigger app change event)
3. Copy some text (to trigger clipboard event)

You should see in the backend terminal:
```
Broadcasting event: EventType.SCREEN_CAPTURED to X clients
✅ Sent EventType.SCREEN_CAPTURED to client
```

### 6. If You See "❌ Failed to send to client: Object of type datetime is not JSON serializable"

The datetime fix didn't apply. Check:
```powershell
# View the Event model
cat d:\.atles\atles-echo\backend\models.py | Select-String -Context 0,5 "class Event"
```

Should show:
```python
class Event(BaseModel):
    """WebSocket event"""
    type: EventType
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
```

If Config class is missing, the fix wasn't applied!

## Common Issues

### Issue: "No events yet" but backend is broadcasting
**Cause**: Frontend not receiving WebSocket messages  
**Fix**: Check browser console for "📨 WebSocket message received"

### Issue: WebSocket keeps disconnecting
**Cause**: Backend not accepting connections or crashing  
**Fix**: Check backend terminal for errors

### Issue: Stats show 0
**Cause**: API endpoint returning wrong data  
**Fix**: Test directly:
```powershell
curl http://localhost:8000/api/system/stats
```

## Expected Working State

**Backend Terminal Should Show:**
```
INFO: Application startup complete.
INFO: ('127.0.0.1', XXXXX) - "WebSocket /ws/events" [accepted]
INFO: WebSocket client connected (total: 1)
DEBUG: Broadcasting event: EventType.SCREEN_CAPTURED to 1 clients
DEBUG: ✅ Sent EventType.SCREEN_CAPTURED to client
```

**Browser Console Should Show:**
```
✅ WebSocket connected successfully
📨 WebSocket message received: {...}
📬 Parsed event type: screen.captured
```

**Dashboard Should Show:**
- Stats with actual numbers (not 0s)
- Recent Events list with event entries
- System Health all green

## If Still Not Working

The datetime serialization fix is critical. If events still aren't showing after manual restart:

1. Verify the fix is in `backend/models.py`
2. Restart backend (uvicorn --reload should auto-reload)
3. Check for broadcast errors in backend logs
4. Open browser dev tools → Network tab → WS tab → click the WebSocket connection → Messages tab to see raw WebSocket traffic

## Quick Test Command

To manually test if backend is broadcasting, try switching between apps or copying text. Within 30 seconds you should see activity in the backend logs.

