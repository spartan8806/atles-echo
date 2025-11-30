"""Clipboard monitoring for code extraction"""
import asyncio
import time
from typing import Callable, Optional
from datetime import datetime
from loguru import logger
import threading
import hashlib

try:
    import win32clipboard
    import win32con
    CLIPBOARD_AVAILABLE = True
except ImportError:
    CLIPBOARD_AVAILABLE = False
    logger.warning("pywin32 not installed. Clipboard monitoring disabled.")
    logger.warning("Install: pip install pywin32")


class ClipboardMonitor:
    """Monitor clipboard for code/text"""
    
    def __init__(
        self,
        on_clipboard_text: Callable,
        interval: int = 2,
        min_text_length: int = 10,
        loop: Optional[asyncio.AbstractEventLoop] = None
    ):
        """Initialize clipboard monitor
        
        Args:
            on_clipboard_text: Callback when clipboard text captured
            interval: Check interval in seconds
            min_text_length: Minimum text length
            loop: Event loop for async callbacks
        """
        if not CLIPBOARD_AVAILABLE:
            raise RuntimeError("Clipboard monitoring requires: pip install pywin32")
        
        self.on_clipboard_text = on_clipboard_text
        self.interval = interval
        self.min_text_length = min_text_length
        self.loop = loop
        
        self.running = False
        self.thread = None
        self.last_hash = None
        
        logger.info(f"ClipboardMonitor initialized (interval: {interval}s)")
    
    def _get_clipboard_text(self) -> Optional[str]:
        """Get text from clipboard
        
        Returns:
            Clipboard text or None
        """
        try:
            win32clipboard.OpenClipboard()
            try:
                if win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
                    text = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
                    return text
                elif win32clipboard.IsClipboardFormatAvailable(win32con.CF_TEXT):
                    text = win32clipboard.GetClipboardData(win32con.CF_TEXT)
                    return text.decode('utf-8', errors='ignore')
            finally:
                win32clipboard.CloseClipboard()
        except Exception as e:
            logger.debug(f"Could not read clipboard: {e}")
        
        return None
    
    def _text_changed(self, text: str) -> bool:
        """Check if text changed from last capture
        
        Args:
            text: Current text
            
        Returns:
            True if changed
        """
        if not text or len(text) < self.min_text_length:
            return False
        
        # Hash the text
        text_hash = hashlib.md5(text.encode()).hexdigest()
        
        # Check if changed
        if text_hash == self.last_hash:
            return False
        
        self.last_hash = text_hash
        return True
    
    def _is_code(self, text: str) -> bool:
        """Heuristic check if text looks like code
        
        Args:
            text: Text to check
            
        Returns:
            True if looks like code
        """
        # Code indicators
        code_indicators = [
            'def ', 'class ', 'import ', 'from ', 'function ',
            'const ', 'let ', 'var ', 'async ', 'await ',
            '{', '}', '()', '=>', '//', '/*', '#',
            'return ', 'if ', 'else ', 'for ', 'while '
        ]
        
        text_lower = text.lower()
        
        # Count indicators
        count = sum(1 for indicator in code_indicators if indicator in text_lower)
        
        # If 3+ indicators, likely code
        return count >= 3
    
    def _monitor_loop(self):
        """Main monitoring loop (runs in thread)"""
        logger.info("Clipboard monitoring started")
        
        while self.running:
            try:
                # Get clipboard text
                text = self._get_clipboard_text()
                
                if text and self._text_changed(text):
                    is_code = self._is_code(text)
                    
                    logger.info(
                        f"Clipboard text captured ({len(text)} chars, "
                        f"code: {is_code})"
                    )
                    
                    # Trigger callback in event loop
                    if self.loop and not self.loop.is_closed():
                        asyncio.run_coroutine_threadsafe(
                            self.on_clipboard_text(
                                text=text,
                                is_code=is_code,
                                timestamp=datetime.now()
                            ),
                            self.loop
                        )
                
                # Sleep
                time.sleep(self.interval)
                
            except Exception as e:
                logger.error(f"Error in clipboard monitor loop: {e}")
                time.sleep(self.interval)
    
    def start(self):
        """Start clipboard monitoring"""
        if self.running:
            logger.warning("Clipboard monitor already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        logger.info("Clipboard monitor started")
    
    def stop(self):
        """Stop clipboard monitoring"""
        if not self.running:
            return
        
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        
        logger.info("Clipboard monitor stopped")
    
    def is_running(self) -> bool:
        """Check if monitor is running"""
        return self.running and self.thread and self.thread.is_alive()

