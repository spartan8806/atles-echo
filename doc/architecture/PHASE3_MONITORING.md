# 🔥 Phase 3: Complete Activity Monitoring

**Version:** v0.2.0  
**Date:** November 30, 2025  
**Status:** ✅ Production Ready

---

## 🎯 Overview

Phase 3 extends ATLES-ECHO with **complete activity monitoring**, transforming it into a true digital twin that captures:

- 📺 **Screen content** (OCR text extraction)
- ⌨️ **Keystrokes** (smart buffering)
- 📋 **Clipboard** (code detection)
- 📱 **Applications** (usage tracking)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Phase 3: Activity Monitors                 │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐  ┌──────────────┐                    │
│  │ Screen       │  │ Keystroke    │                    │
│  │ Monitor      │  │ Monitor      │                    │
│  │ (OCR)        │  │ (Buffered)   │                    │
│  └──────┬───────┘  └──────┬───────┘                    │
│         │                  │                            │
│         │    ┌──────────────────┐                       │
│         └───▶│  Event Loop      │◀────┐                 │
│              │  (Thread-safe)   │     │                 │
│         ┌───▶│                  │◀────┘                 │
│         │    └──────────────────┘                       │
│         │                  │                            │
│  ┌──────┴───────┐  ┌──────┴───────┐                    │
│  │ Clipboard    │  │ Application  │                    │
│  │ Monitor      │  │ Monitor      │                    │
│  └──────────────┘  └──────────────┘                    │
│                                                          │
└──────────────────────┬───────────────────────────────────┘
                       │
                       ▼
            ┌──────────────────────┐
            │ Embedding Engine     │
            │ Knowledge Base       │
            │ Vector DB            │
            └──────────────────────┘
```

---

## 📊 Data Flow

### 1. Screen Monitor Flow

```
Screen Capture (MSS)
    ↓
OCR (Tesseract) → Extract Text
    ↓
Change Detection (MD5 hash)
    ↓
Thread-safe callback → Event Loop
    ↓
Embedding Generation
    ↓
Storage (Vector DB + Knowledge DB)
    ↓
WebSocket Broadcast → Dashboard
```

### 2. Keystroke Monitor Flow

```
Keyboard Input (pynput)
    ↓
Process Whitelist Check
    ↓
Buffer Accumulation (5s timeout)
    ↓
Sensitive Context Filter
    ↓
Thread-safe callback → Event Loop
    ↓
Embedding + Storage
```

### 3. Clipboard Monitor Flow

```
Clipboard Poll (2s interval)
    ↓
Text Extraction (win32clipboard)
    ↓
Change Detection + Code Detection
    ↓
Thread-safe callback → Event Loop
    ↓
Embedding + Storage
```

### 4. Application Monitor Flow

```
Active Window Poll (5s interval)
    ↓
Process Info (psutil + win32)
    ↓
App Change Detection
    ↓
Duration Calculation
    ↓
Thread-safe callback → Event Loop
    ↓
Storage (metadata only)
```

---

## 🔧 Component Details

### Screen Monitor (`watchers/screen_monitor.py`)

**Purpose:** Capture and OCR screen content

**Key Features:**
- Uses `mss` for fast screen capture
- `pytesseract` for OCR text extraction
- MD5 hashing for change detection
- Optional screenshot saving
- Configurable capture interval

**Configuration:**
```python
SCREEN_CAPTURE_INTERVAL = 30  # seconds
SCREEN_SAVE_SCREENSHOTS = False  # save images?
SCREEN_MIN_TEXT_LENGTH = 10  # min chars
```

**Storage Format:**
```python
{
    "content": "extracted OCR text",
    "source_type": "screen",
    "source_path": "chrome.exe - GitHub",
    "metadata": {
        "window_title": "GitHub - ATLES-ECHO",
        "process": "chrome.exe",
        "screenshot": "/path/to/screenshot.jpg",
        "capture_time": "2025-11-30T02:00:00"
    }
}
```

---

### Keystroke Monitor (`watchers/keystroke_monitor.py`)

**Purpose:** Smart keystroke logging with privacy controls

**Key Features:**
- Buffers keystrokes into meaningful chunks
- Whitelist-only (specified apps)
- Excludes password fields
- 5-second flush timeout
- Minimum buffer length (20 chars)

**Configuration:**
```python
KEYSTROKE_BUFFER_TIMEOUT = 5  # seconds
KEYSTROKE_MIN_LENGTH = 20  # chars
KEYSTROKE_WHITELIST_APPS = [
    "Code.exe",
    "cursor.exe",
    "WindowsTerminal.exe",
    "powershell.exe",
    "cmd.exe",
    "python.exe"
]
```

**Privacy Controls:**
- ✅ Whitelist apps only
- ✅ Password field detection
- ✅ Sensitive keyword filtering
- ✅ Easy pause/disable

**Storage Format:**
```python
{
    "content": "import asyncio\nloop = asyncio.get_event_loop()",
    "source_type": "keystroke",
    "source_path": "Code.exe - main.py",
    "metadata": {
        "app": "Code.exe",
        "window_title": "main.py - Visual Studio Code",
        "capture_time": "2025-11-30T02:00:00"
    }
}
```

---

### Clipboard Monitor (`watchers/clipboard_monitor.py`)

**Purpose:** Monitor clipboard for copied text/code

**Key Features:**
- Polls clipboard every 2 seconds
- Change detection (MD5)
- Code detection heuristics
- Windows clipboard API

**Configuration:**
```python
CLIPBOARD_CHECK_INTERVAL = 2  # seconds
CLIPBOARD_MIN_LENGTH = 10  # chars
```

**Code Detection:**
Checks for indicators like:
- `def `, `class `, `import `, `function `
- `{`, `}`, `()`, `=>`
- `//`, `/*`, `#`
- `return `, `if `, `for `, `while `

**Storage Format:**
```python
{
    "content": "from core.echo_client import EchoClient",
    "source_type": "clipboard",
    "source_path": "clipboard",
    "metadata": {
        "is_code": true,
        "capture_time": "2025-11-30T02:00:00"
    }
}
```

---

### Application Monitor (`watchers/app_monitor.py`)

**Purpose:** Track application usage patterns

**Key Features:**
- Polls active window every 5 seconds
- Tracks app switches
- Calculates time in each app
- Session statistics

**Configuration:**
```python
APP_CHECK_INTERVAL = 5  # seconds
```

**Storage Format:**
```python
{
    "content": "Using Chrome.exe: GitHub - ATLES-ECHO",
    "source_type": "app_usage",
    "source_path": "C:\\Program Files\\Google\\Chrome\\chrome.exe",
    "metadata": {
        "app_name": "chrome.exe",
        "window_title": "GitHub - ATLES-ECHO",
        "previous_app": "Code.exe:main.py",
        "previous_duration": 120.5,
        "timestamp": "2025-11-30T02:00:00"
    }
}
```

---

## 🔒 Privacy & Security

### Privacy-First Design

**Whitelist Control:**
- Only specified apps are monitored
- Easy to add/remove apps
- Default: development tools only

**Sensitive Data Exclusion:**
```python
sensitive_indicators = {
    "password", "passwd", "pwd", 
    "secret", "token", "key", "api"
}
```

**User Control:**
```python
ENABLE_SCREEN_MONITOR = True/False
ENABLE_KEYSTROKE_MONITOR = True/False
ENABLE_CLIPBOARD_MONITOR = True/False
ENABLE_APP_MONITOR = True/False
```

### Data Encryption

**At Rest:**
- Optional AES-256 encryption
- Configurable: `ENCRYPT_AT_REST = True`

**Storage:**
- All local (no cloud)
- User-controlled deletion
- Easy backup

---

## ⚡ Performance

### Resource Usage

| Monitor | CPU | Memory | I/O |
|---------|-----|--------|-----|
| Screen | Low-Med | ~50MB | Low |
| Keystroke | Minimal | ~10MB | Minimal |
| Clipboard | Minimal | ~5MB | Minimal |
| App | Minimal | ~10MB | Minimal |

### Optimization Strategies

**Screen Monitor:**
- Change detection (skip unchanged screens)
- Configurable interval (balance quality vs performance)
- Optional screenshot compression

**Keystroke Monitor:**
- Buffering (batch processing)
- Selective monitoring (whitelist only)

**Clipboard Monitor:**
- Change detection (MD5 hashing)
- Skip duplicates

**App Monitor:**
- Efficient polling (5s default)
- Minimal process queries

---

## 🧪 Testing

### Unit Tests

```python
# Test screen monitor
def test_screen_capture():
    monitor = ScreenMonitor(...)
    monitor.start()
    time.sleep(35)  # Wait for capture
    assert monitor.last_text_hash is not None

# Test keystroke buffer
def test_keystroke_buffer():
    monitor = KeystrokeMonitor(...)
    monitor.start()
    # Simulate typing
    assert len(monitor.buffer) > 0

# Test clipboard detection
def test_clipboard_code_detection():
    monitor = ClipboardMonitor(...)
    is_code = monitor._is_code("def hello(): return 'world'")
    assert is_code == True
```

### Integration Tests

```bash
# Full system test
python test_phase3_monitors.py

# Expected output:
# ✅ Screen monitor: Capturing
# ✅ Keystroke monitor: Buffering
# ✅ Clipboard monitor: Watching
# ✅ App monitor: Tracking
```

---

## 📈 Metrics

### Event Types

```python
EventType.SCREEN_CAPTURED      # Screen OCR
EventType.KEYSTROKE_CAPTURED   # Keystroke buffer
EventType.CLIPBOARD_CAPTURED   # Clipboard copy
EventType.APP_CHANGED          # App switch
```

### Monitoring

**Dashboard metrics:**
- Total screen captures
- Total keystroke buffers
- Total clipboard captures
- App usage breakdown
- Capture frequency

---

## 🔧 Troubleshooting

### Screen Monitor Issues

**Problem:** OCR not working  
**Solution:** Install Tesseract OCR  
**Link:** https://github.com/UB-Mannheim/tesseract/wiki

**Problem:** No text extracted  
**Solution:** Check screen has readable text, adjust interval

### Keystroke Monitor Issues

**Problem:** Not capturing keystrokes  
**Solution:** Check if app is in whitelist

**Problem:** Password fields captured  
**Solution:** Verify `exclude_passwords=True`, check logs

### Clipboard Monitor Issues

**Problem:** Clipboard not detected  
**Solution:** Ensure `pywin32` installed, check permissions

### App Monitor Issues

**Problem:** App changes not tracked  
**Solution:** Check `psutil` installed, verify permissions

---

## 📚 API Reference

### Screen Monitor

```python
ScreenMonitor(
    on_screen_text: Callable,
    interval: int = 30,
    ocr_enabled: bool = True,
    save_screenshots: bool = False,
    screenshot_dir: Optional[Path] = None,
    min_text_length: int = 10,
    loop: Optional[asyncio.AbstractEventLoop] = None
)
```

### Keystroke Monitor

```python
KeystrokeMonitor(
    on_text_buffer: Callable,
    buffer_timeout: int = 5,
    min_buffer_length: int = 20,
    whitelist_processes: Optional[List[str]] = None,
    exclude_passwords: bool = True,
    loop: Optional[asyncio.AbstractEventLoop] = None
)
```

### Clipboard Monitor

```python
ClipboardMonitor(
    on_clipboard_text: Callable,
    interval: int = 2,
    min_text_length: int = 10,
    loop: Optional[asyncio.AbstractEventLoop] = None
)
```

### App Monitor

```python
AppMonitor(
    on_app_change: Callable,
    interval: int = 5,
    loop: Optional[asyncio.AbstractEventLoop] = None
)
```

---

## 🎯 Use Cases

### 1. Development Workflow Capture

Captures your entire coding session:
- Code on screen → OCR
- Code you type → Keystrokes
- Code you copy → Clipboard
- IDEs you use → App tracking

**Search:** "How did I implement async file handling?"  
**Finds:** All sources!

### 2. Research Session Tracking

Captures research activities:
- Papers on screen → OCR
- Notes you type → Keystrokes
- Quotes you copy → Clipboard
- Browser/PDF viewer → App tracking

### 3. Writing/Documentation

Captures writing process:
- Docs on screen → OCR
- Text you type → Keystrokes
- References you copy → Clipboard
- Editors you use → App tracking

---

## 🚀 Future Enhancements

**Planned for v0.3:**
- [ ] Screenshot thumbnail UI
- [ ] Activity timeline visualization
- [ ] Pattern recognition (common workflows)
- [ ] Smart summarization (daily/weekly reports)
- [ ] Export capabilities (markdown, PDF)
- [ ] Advanced privacy controls (blur sensitive areas)

---

**Status:** ✅ Production Ready  
**Version:** v0.2.0  
**Last Updated:** November 30, 2025

