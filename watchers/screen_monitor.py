"""Screen monitoring with OCR text extraction"""
import asyncio
import time
from typing import Callable, Optional
from pathlib import Path
from datetime import datetime
from loguru import logger
import threading
import hashlib

try:
    import mss
    import pytesseract
    from PIL import Image
    import io
    MSS_AVAILABLE = True
except ImportError:
    MSS_AVAILABLE = False
    logger.warning("mss/pytesseract not installed. Screen monitoring disabled.")
    logger.warning("Install: pip install mss pytesseract pillow")


class ScreenMonitor:
    """Monitor screen and extract text via OCR"""
    
    def __init__(
        self,
        on_screen_text: Callable,
        interval: int = 30,
        ocr_enabled: bool = True,
        save_screenshots: bool = False,
        screenshot_dir: Optional[Path] = None,
        min_text_length: int = 10,
        loop: Optional[asyncio.AbstractEventLoop] = None
    ):
        """Initialize screen monitor
        
        Args:
            on_screen_text: Callback when text extracted
            interval: Capture interval in seconds
            ocr_enabled: Whether to run OCR
            save_screenshots: Whether to save screenshot files
            screenshot_dir: Directory to save screenshots
            min_text_length: Minimum text length to trigger callback
            loop: Event loop for async callbacks
        """
        if not MSS_AVAILABLE:
            raise RuntimeError("Screen monitoring requires: pip install mss pytesseract pillow")
        
        self.on_screen_text = on_screen_text
        self.interval = interval
        self.ocr_enabled = ocr_enabled
        self.save_screenshots = save_screenshots
        self.screenshot_dir = screenshot_dir
        self.min_text_length = min_text_length
        self.loop = loop
        
        self.running = False
        self.thread = None
        self.last_text_hash = None
        
        # Create screenshot directory
        if self.save_screenshots and self.screenshot_dir:
            self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(
            f"ScreenMonitor initialized (interval: {interval}s, "
            f"OCR: {ocr_enabled}, save: {save_screenshots})"
        )
    
    def _get_active_window_title(self) -> str:
        """Get active window title"""
        try:
            import win32gui
            hwnd = win32gui.GetForegroundWindow()
            return win32gui.GetWindowText(hwnd)
        except Exception as e:
            logger.debug(f"Could not get window title: {e}")
            return "Unknown"
    
    def _get_active_process(self) -> str:
        """Get active process name"""
        try:
            import win32gui
            import win32process
            import psutil
            
            hwnd = win32gui.GetForegroundWindow()
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            return process.name()
        except Exception as e:
            logger.debug(f"Could not get process: {e}")
            return "Unknown"
    
    def _capture_screen(self) -> Optional[Image.Image]:
        """Capture screenshot of primary monitor
        
        Returns:
            PIL Image or None
        """
        try:
            with mss.mss() as sct:
                # Capture primary monitor
                monitor = sct.monitors[1]
                screenshot = sct.grab(monitor)
                
                # Convert to PIL Image
                img = Image.frombytes(
                    'RGB',
                    (screenshot.width, screenshot.height),
                    screenshot.rgb
                )
                
                return img
        except Exception as e:
            logger.error(f"Screen capture failed: {e}")
            return None
    
    def _extract_text(self, image: Image.Image) -> str:
        """Extract text from image using OCR
        
        Args:
            image: PIL Image
            
        Returns:
            Extracted text
        """
        try:
            # Run Tesseract OCR
            text = pytesseract.image_to_string(image)
            return text.strip()
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            return ""
    
    def _text_changed(self, text: str) -> bool:
        """Check if text changed significantly from last capture
        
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
        if text_hash == self.last_text_hash:
            return False
        
        self.last_text_hash = text_hash
        return True
    
    def _monitor_loop(self):
        """Main monitoring loop (runs in thread)"""
        logger.info("Screen monitoring started")
        
        while self.running:
            try:
                start = time.time()
                
                # Get window info
                window_title = self._get_active_window_title()
                process_name = self._get_active_process()
                
                # Capture screen
                image = self._capture_screen()
                if not image:
                    time.sleep(self.interval)
                    continue
                
                # Extract text via OCR
                text = ""
                if self.ocr_enabled:
                    text = self._extract_text(image)
                
                # Check if text changed significantly
                if text and self._text_changed(text):
                    logger.info(
                        f"Screen text extracted ({len(text)} chars, "
                        f"app: {process_name})"
                    )
                    
                    # Save screenshot (optional)
                    screenshot_path = None
                    if self.save_screenshots and self.screenshot_dir:
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        screenshot_path = self.screenshot_dir / f"screen_{timestamp}.jpg"
                        image.save(screenshot_path, "JPEG", quality=85, optimize=True)
                    
                    # Trigger callback in event loop
                    if self.loop and not self.loop.is_closed():
                        asyncio.run_coroutine_threadsafe(
                            self.on_screen_text(
                                text=text,
                                window_title=window_title,
                                process_name=process_name,
                                screenshot_path=str(screenshot_path) if screenshot_path else None
                            ),
                            self.loop
                        )
                
                # Sleep until next capture
                elapsed = time.time() - start
                sleep_time = max(0, self.interval - elapsed)
                time.sleep(sleep_time)
                
            except Exception as e:
                logger.error(f"Error in screen monitor loop: {e}")
                time.sleep(self.interval)
    
    def start(self):
        """Start screen monitoring"""
        if self.running:
            logger.warning("Screen monitor already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        logger.info("Screen monitor started")
    
    def stop(self):
        """Stop screen monitoring"""
        if not self.running:
            return
        
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        
        logger.info("Screen monitor stopped")
    
    def is_running(self) -> bool:
        """Check if monitor is running"""
        return self.running and self.thread and self.thread.is_alive()

