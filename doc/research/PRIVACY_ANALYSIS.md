# 🛡️ Privacy Analysis: Phase 3 Activity Monitoring

**Date:** November 30, 2025  
**Version:** v0.2.0

---

## 🎯 Executive Summary

Phase 3 activity monitoring introduces comprehensive data collection. This document analyzes privacy implications and implemented safeguards.

**Bottom Line:** With proper configuration, Phase 3 is **privacy-respectful** and **user-controlled**.

---

## 📊 Data Collection Analysis

### What Gets Collected

| Monitor | Data Type | Sensitivity | Storage |
|---------|-----------|-------------|---------|
| **Screen** | OCR text | HIGH | Text only (no raw images by default) |
| **Keystroke** | Typed text | VERY HIGH | Buffered text (not individual keys) |
| **Clipboard** | Copied text | MEDIUM | Text content |
| **App** | App names, windows | LOW | Metadata only |

---

## 🔒 Privacy Safeguards Implemented

### 1. Screen Monitor

**What It Captures:**
- Text visible on screen (via OCR)
- Active window title
- Process name
- Optional: Screenshot (disabled by default)

**Privacy Controls:**
✅ **Change detection** - Only stores when screen content changes  
✅ **Text-only by default** - No image storage unless enabled  
✅ **Configurable interval** - Adjust capture frequency  
✅ **Easy disable** - `ENABLE_SCREEN_MONITOR = False`

**Risks:**
- ⚠️ May capture sensitive info visible on screen
- ⚠️ OCR errors may misinterpret text

**Mitigations:**
```python
# Disable for privacy
ENABLE_SCREEN_MONITOR = False

# Or increase interval
SCREEN_CAPTURE_INTERVAL = 300  # 5 minutes
```

---

### 2. Keystroke Monitor

**What It Captures:**
- Text typed in whitelisted apps
- Window context
- Time of typing

**Privacy Controls:**
✅ **Whitelist-only** - Only monitors approved apps  
✅ **Password exclusion** - Detects and skips password fields  
✅ **Smart buffering** - Groups into meaningful chunks  
✅ **Sensitive keyword filter** - Skips contexts with "password", "secret", etc.

**Default Whitelist:**
```python
KEYSTROKE_WHITELIST_APPS = [
    "Code.exe",           # VS Code
    "cursor.exe",         # Cursor
    "WindowsTerminal.exe", # Terminal
    "powershell.exe",
    "cmd.exe",
    "python.exe"
]
```

**What's EXCLUDED:**
- ❌ Password fields (automatic detection)
- ❌ Apps not in whitelist
- ❌ Contexts with sensitive keywords

**Risks:**
- ⚠️ HIGHEST privacy risk
- ⚠️ Could capture sensitive commands
- ⚠️ Could capture API keys if typed

**Mitigations:**
```python
# Disable entirely
ENABLE_KEYSTROKE_MONITOR = False

# Reduce whitelist
KEYSTROKE_WHITELIST_APPS = ["Code.exe"]  # Only VS Code

# Or use exclude pattern
sensitive_indicators = {
    "password", "token", "api_key", 
    "secret", "credential"
}
```

---

### 3. Clipboard Monitor

**What It Captures:**
- Text copied to clipboard
- Code detection flag
- Timestamp

**Privacy Controls:**
✅ **Text-only** - No images/files  
✅ **Change detection** - No duplicates  
✅ **Code detection** - Identifies code vs other text  
✅ **Minimum length** - Skips short text

**Risks:**
- ⚠️ May capture passwords if copied
- ⚠️ May capture API keys
- ⚠️ May capture private notes

**Mitigations:**
```python
# Disable
ENABLE_CLIPBOARD_MONITOR = False

# Increase minimum length
CLIPBOARD_MIN_LENGTH = 50  # Skip short text

# Add content filtering
def _is_sensitive(text):
    return any(word in text.lower() 
               for word in ['password', 'key', 'secret'])
```

---

### 4. Application Monitor

**What It Captures:**
- Application names
- Window titles
- Time in each app
- Switch patterns

**Privacy Controls:**
✅ **Metadata only** - No content  
✅ **Local storage** - No external transmission  
✅ **Minimal data** - Just app names and durations

**Risks:**
- ⚠️ LOW - Reveals usage patterns
- ⚠️ Window titles may contain sensitive info

**Mitigations:**
```python
# Disable
ENABLE_APP_MONITOR = False

# Filter window titles
def _sanitize_title(title):
    # Remove potentially sensitive parts
    return title.split('-')[0]  # Keep app name only
```

---

## 🔐 Storage & Access Control

### Local-Only Storage

**All data stored locally:**
```
d:\.atles\atles-echo\data\
├── metadata\knowledge.db  # SQLite (local)
├── embeddings\main.faiss  # FAISS (local)
└── screenshots\          # Optional images
```

**No external transmission:**
- ✅ No cloud sync by default
- ✅ No telemetry
- ✅ No analytics
- ✅ No API calls (except to local ECHO)

### Encryption at Rest

**Optional AES-256 encryption:**
```python
ENCRYPT_AT_REST = True
ENCRYPTION_KEY = "your-secure-key-here"
```

**What gets encrypted:**
- Knowledge database
- FAISS metadata
- Optional: FAISS index

---

## 🎛️ User Control

### Granular Enable/Disable

```python
# In config.py
ENABLE_SCREEN_MONITOR = True      # Screen OCR
ENABLE_KEYSTROKE_MONITOR = True   # Keystroke logging
ENABLE_CLIPBOARD_MONITOR = True   # Clipboard monitoring
ENABLE_APP_MONITOR = True         # App tracking
```

### Runtime Pause

```python
# Via API
POST /api/system/pause
{
    "duration_minutes": 60  # Pause for 1 hour
}
```

### Data Deletion

```python
# Delete all Phase 3 data
DELETE /api/knowledge?source_type=screen
DELETE /api/knowledge?source_type=keystroke
DELETE /api/knowledge?source_type=clipboard
DELETE /api/knowledge?source_type=app_usage
```

---

## 📋 Privacy Compliance

### GDPR Considerations

**Data Controller:** User (you own the system)  
**Data Processor:** Local system only  
**Data Subject:** User (you)

**Rights Implemented:**
- ✅ Right to access (search API)
- ✅ Right to erasure (delete endpoints)
- ✅ Right to portability (export capability)
- ✅ Right to restriction (pause/disable)

### Best Practices

**For Personal Use:**
1. ✅ Local storage only
2. ✅ Encryption enabled
3. ✅ Minimal collection (disable unused monitors)
4. ✅ Regular data review/cleanup

**For Shared Machines:**
1. ⚠️ **NOT RECOMMENDED**
2. If required:
   - Separate user profiles
   - Encrypted storage
   - Password-protected access
   - Clear usage notice

---

## 🚨 Risk Assessment

### Risk Matrix

| Monitor | Privacy Risk | Data Sensitivity | User Control | Overall Risk |
|---------|--------------|------------------|--------------|--------------|
| Screen | HIGH | HIGH | GOOD | MEDIUM |
| Keystroke | VERY HIGH | VERY HIGH | EXCELLENT | MEDIUM |
| Clipboard | MEDIUM | MEDIUM | GOOD | LOW |
| App | LOW | LOW | GOOD | LOW |

### Threat Scenarios

**1. Data Breach (Local)**
- **Threat:** Unauthorized access to local machine
- **Impact:** HIGH - All collected data exposed
- **Mitigation:** Encryption at rest, OS-level security

**2. Malware/Keylogger**
- **Threat:** Malware reads ECHO database
- **Impact:** HIGH - Historical activity exposed
- **Mitigation:** Encryption, antivirus, regular scans

**3. Accidental Exposure**
- **Threat:** User shares screen with ECHO UI open
- **Impact:** MEDIUM - Recent activity visible
- **Mitigation:** Privacy mode UI, pause feature

**4. Insider Threat**
- **Threat:** Someone with physical access
- **Impact:** HIGH - Full data access
- **Mitigation:** OS login, disk encryption, ECHO encryption

---

## ✅ Recommended Configuration

### High Privacy

```python
# Minimal monitoring
ENABLE_SCREEN_MONITOR = False      # Disabled
ENABLE_KEYSTROKE_MONITOR = False   # Disabled
ENABLE_CLIPBOARD_MONITOR = True    # Code snippets only
ENABLE_APP_MONITOR = True          # Usage patterns

# Encryption
ENCRYPT_AT_REST = True

# Longer intervals
CLIPBOARD_CHECK_INTERVAL = 10  # 10 seconds
APP_CHECK_INTERVAL = 30        # 30 seconds
```

### Balanced (Default)

```python
# All monitors enabled with safeguards
ENABLE_SCREEN_MONITOR = True
ENABLE_KEYSTROKE_MONITOR = True
ENABLE_CLIPBOARD_MONITOR = True
ENABLE_APP_MONITOR = True

# Conservative settings
SCREEN_CAPTURE_INTERVAL = 30
SCREEN_SAVE_SCREENSHOTS = False
KEYSTROKE_WHITELIST_APPS = ["Code.exe", "cursor.exe"]
```

### Maximum Collection

```python
# All monitors, frequent capture
ENABLE_SCREEN_MONITOR = True
ENABLE_KEYSTROKE_MONITOR = True
ENABLE_CLIPBOARD_MONITOR = True
ENABLE_APP_MONITOR = True

# Aggressive settings
SCREEN_CAPTURE_INTERVAL = 10  # 10 seconds
SCREEN_SAVE_SCREENSHOTS = True
KEYSTROKE_WHITELIST_APPS = [...]  # Many apps

# REQUIRES: Strong encryption
ENCRYPT_AT_REST = True
```

---

## 📝 User Agreement Template

**ATLES-ECHO Phase 3 Monitoring**

By enabling Phase 3 monitoring, you acknowledge:

1. ✅ I understand what data is collected
2. ✅ I control what monitors are enabled
3. ✅ All data stays on my local machine
4. ✅ I can pause/delete data anytime
5. ✅ I have configured appropriate safeguards
6. ✅ This is for personal use only
7. ✅ I will not monitor others without consent

---

## 🔮 Future Privacy Enhancements

**Planned:**
- [ ] Visual privacy mode (blur UI)
- [ ] Auto-pause in specific apps
- [ ] Content-based filtering (regex patterns)
- [ ] Retention policies (auto-delete old data)
- [ ] Privacy dashboard (what's collected)
- [ ] Anonymization options
- [ ] Differential privacy for embeddings

---

## 📚 References

- **GDPR:** https://gdpr.eu/
- **Privacy by Design:** https://www.ipc.on.ca/privacy-by-design/
- **Microsoft Privacy:** https://privacy.microsoft.com/
- **EFF Privacy Guide:** https://www.eff.org/issues/privacy

---

**Conclusion:**

Phase 3 monitoring is a **powerful tool** for personal productivity. With proper configuration and awareness, it can be used **responsibly** and **privately**.

**Key Principle:** You control your data. You decide what gets collected. You can delete it anytime.

**Status:** ✅ Privacy-Reviewed  
**Last Updated:** November 30, 2025

