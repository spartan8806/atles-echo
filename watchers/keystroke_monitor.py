"""Keystroke monitoring with smart buffering"""
import asyncio
import time
from typing import Callable, Optional, List, Set
from pathlib import Path
from datetime import datetime
from loguru import logger
import threading

try:
    from pynput import keyboard
    PYNPUT_AVAILABLE = True
except ImportError:
    PYNPUT_AVAILABLE = False
    logger.warning("pynput not installed. Keystroke monitoring disabled.")
    logger.warning("Install: pip install pynput")


class KeystrokeMonitor:
    """Monitor keystrokes with smart buffering and privacy controls"""
    
    def __init__(
        self,
        on_text_buffer: Callable,
        buffer_timeout: int = 5,
        min_buffer_length: int = 20,
        whitelist_processes: Optional[List[str]] = None,
        exclude_passwords: bool = True,
        loop: Optional[asyncio.AbstractEventLoop] = None
    ):
        """Initialize keystroke monitor
        
        Args:
            on_text_buffer: Callback when text buffer is ready
            buffer_timeout: Seconds before flushing buffer
            min_buffer_length: Minimum buffer length to trigger
            whitelist_processes: Only monitor these processes
            exclude_passwords: Exclude password-like input
            loop: Event loop for async callbacks
        """
        if not PYNPUT_AVAILABLE:
            raise RuntimeError("Keystroke monitoring requires: pip install pynput")
        
        self.on_text_buffer = on_text_buffer
        self.buffer_timeout = buffer_timeout
        self.min_buffer_length = min_buffer_length
        self.whitelist_processes = set(whitelist_processes or [
            "Code.exe",  # VS Code
            "cursor.exe",  # Cursor
            "WindowsTerminal.exe",  # Windows Terminal
            "powershell.exe",
            "cmd.exe",
            "python.exe",
        ])
        self.exclude_passwords = exclude_passwords
        self.loop = loop
        
        self.running = False
        self.listener = None
        self.buffer = []
        self.last_key_time = time.time()
        self.flush_thread = None
        
        # Sensitive key patterns
        self.sensitive_indicators = {
            "password", "passwd", "pwd", "secret", "token", "key", "api"
        }
        
        logger.info(
            f"KeystrokeMonitor initialized (buffer: {buffer_timeout}s, "
            f"whitelist: {len(self.whitelist_processes)} apps)"
        )
    
    def _is_active_process_whitelisted(self) -> bool:
        """Check if active process is whitelisted"""
        try:
            import win32gui
            import win32process
            import psutil
            
            hwnd = win32gui.GetForegroundWindow()
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            
            return process.name() in self.whitelist_processes
        except Exception as e:
            logger.debug(f"Could not check process: {e}")
            return False
    
    def _get_active_context(self) -> dict:
        """Get current context (app, window, file)"""
        try:
            import win32gui
            import win32process
            import psutil
            
            hwnd = win32gui.GetForegroundWindow()
            window_title = win32gui.GetWindowText(hwnd)
            
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            
            return {
                "app": process.name(),
                "window_title": window_title,
                "pid": pid
            }
        except Exception as e:
            logger.debug(f"Could not get context: {e}")
            return {"app": "Unknown", "window_title": "Unknown", "pid": 0}
    
    def _is_sensitive_context(self, context: dict) -> bool:
        """Check if current context is sensitive (password field, etc.)
        
        Args:
            context: Context dict
            
        Returns:
            True if sensitive
        """
        if not self.exclude_passwords:
            return False
        
        # Check window title for sensitive indicators
        window_title = context.get("window_title", "").lower()
        
        for indicator in self.sensitive_indicators:
            if indicator in window_title:
                return True
        
        return False
    
    def _flush_buffer(self):
        """Flush current buffer to callback"""
        if not self.buffer or len(self.buffer) < self.min_buffer_length:
            return
        
        # Get context
        context = self._get_active_context()
        
        # Check if sensitive
        if self._is_sensitive_context(context):
            logger.debug("Skipping sensitive context")
            self.buffer = []
            return
        
        # Join buffer
        text = ''.join(self.buffer)
        
        logger.info(
            f"Keystroke buffer flushed ({len(text)} chars, "
            f"app: {context['app']})"
        )
        
        # Trigger callback in event loop
        if self.loop and not self.loop.is_closed():
            asyncio.run_coroutine_threadsafe(
                self.on_text_buffer(
                    text=text,
                    context=context,
                    timestamp=datetime.now()
                ),
                self.loop
            )
        
        # Clear buffer
        self.buffer = []
    
    def _buffer_flush_loop(self):
        """Background thread to flush buffer on timeout"""
        while self.running:
            time.sleep(1)
            
            # Check if buffer timeout reached
            if self.buffer and (time.time() - self.last_key_time) >= self.buffer_timeout:
                self._flush_buffer()
    
    def _on_press(self, key):
        """Handle key press event"""
        try:
            # Check if in whitelisted app
            if not self._is_active_process_whitelisted():
                return
            
            # Update last key time
            self.last_key_time = time.time()
            
            # Convert key to character
            try:
                char = key.char
            except AttributeError:
                # Special key
                if key == keyboard.Key.space:
                    char = ' '
                elif key == keyboard.Key.enter:
                    char = '\n'
                elif key == keyboard.Key.tab:
                    char = '\t'
                elif key == keyboard.Key.backspace:
                    # Remove last character
                    if self.buffer:
                        self.buffer.pop()
                    return
                else:
                    return
            
            # Add to buffer
            if char:
                self.buffer.append(char)
            
        except Exception as e:
            logger.error(f"Error processing key: {e}")
    
    def start(self):
        """Start keystroke monitoring"""
        if self.running:
            logger.warning("Keystroke monitor already running")
            return
        
        self.running = True
        
        # Start keyboard listener
        self.listener = keyboard.Listener(on_press=self._on_press)
        self.listener.start()
        
        # Start buffer flush thread
        self.flush_thread = threading.Thread(
            target=self._buffer_flush_loop,
            daemon=True
        )
        self.flush_thread.start()
        
        logger.info("Keystroke monitor started")
    
    def stop(self):
        """Stop keystroke monitoring"""
        if not self.running:
            return
        
        self.running = False
        
        # Flush remaining buffer
        self._flush_buffer()
        
        # Stop listener
        if self.listener:
            self.listener.stop()
        
        # Wait for flush thread
        if self.flush_thread:
            self.flush_thread.join(timeout=5)
        
        logger.info("Keystroke monitor stopped")
    
    def is_running(self) -> bool:
        """Check if monitor is running"""
        return self.running and self.listener and self.listener.is_alive()

