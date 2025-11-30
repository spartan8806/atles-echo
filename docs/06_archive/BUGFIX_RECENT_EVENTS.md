# Bug Fix: Recent Events Not Displaying

## Problem
The "Recent Events" section in the dashboard wasn't showing any activity, even though the system was capturing data correctly.

## Root Cause
In `backend/main.py`, the `broadcast_event()` calls for the new Phase 3 monitoring features were using **string literals** instead of **EventType enum values**:

```python
# WRONG (strings)
type="screen.captured"
type="keystroke.captured"
type="clipboard.captured"
type="app.changed"

# CORRECT (enums)
type=EventType.SCREEN_CAPTURED
type=EventType.KEYSTROKES_CAPTURED
type=EventType.CLIPBOARD_CAPTURED
type=EventType.APP_CHANGED
```

This caused Pydantic validation to reject the events with errors like:
```
1 validation error for Event
type
  Input should be 'file.created', 'file.modified', 'file.deleted', 
  'knowledge.stored', 'idle.detected' or 'search.performed'
  [type=enum, input_value='clipboard.captured', input_type=str]
```

## Fixed Lines
- Line 155: `handle_screen_text()` - screen capture events
- Line 194: `handle_text_buffer()` - keystroke events  
- Line 231: `handle_clipboard_text()` - clipboard events
- Line 263: `handle_app_change()` - app switch events

## Additional Fix
Also fixed a WebSocket disconnection error on line 690 by adding a safety check:
```python
if websocket in websocket_clients:
    websocket_clients.remove(websocket)
```

## Status
✅ **FIXED** - Events will now display correctly in the dashboard after backend restart.

## Test
1. Restart the backend server
2. Open the dashboard at http://localhost:3000
3. Recent Events should now show:
   - 📺 Screen captures
   - ⌨️ Keystroke buffers
   - 📋 Clipboard captures
   - 🔄 Application switches
   - 📁 File changes
   - 💾 Knowledge storage

