"""Application usage monitoring"""
import asyncio
import time
from typing import Callable, Optional, Dict
from datetime import datetime
from loguru import logger
import threading

try:
    import win32gui
    import win32process
    import psutil
    APP_MONITOR_AVAILABLE = True
except ImportError:
    APP_MONITOR_AVAILABLE = False
    logger.warning("psutil/pywin32 not installed. App monitoring disabled.")
    logger.warning("Install: pip install psutil pywin32")


class AppMonitor:
    """Monitor application usage"""
    
    def __init__(
        self,
        on_app_change: Callable,
        interval: int = 5,
        loop: Optional[asyncio.AbstractEventLoop] = None
    ):
        """Initialize app monitor
        
        Args:
            on_app_change: Callback when app changes
            interval: Check interval in seconds
            loop: Event loop for async callbacks
        """
        if not APP_MONITOR_AVAILABLE:
            raise RuntimeError("App monitoring requires: pip install psutil pywin32")
        
        self.on_app_change = on_app_change
        self.interval = interval
        self.loop = loop
        
        self.running = False
        self.thread = None
        self.current_app = None
        self.app_start_time = None
        self.session_data = {}
        
        logger.info(f"AppMonitor initialized (interval: {interval}s)")
    
    def _get_active_app(self) -> Dict:
        """Get active application info
        
        Returns:
            Dict with app info
        """
        try:
            hwnd = win32gui.GetForegroundWindow()
            window_title = win32gui.GetWindowText(hwnd)
            
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            
            return {
                "app_name": process.name(),
                "window_title": window_title,
                "pid": pid,
                "exe_path": process.exe(),
                "timestamp": datetime.now()
            }
        except Exception as e:
            logger.debug(f"Could not get active app: {e}")
            return None
    
    def _monitor_loop(self):
        """Main monitoring loop (runs in thread)"""
        logger.info("Application monitoring started")
        
        while self.running:
            try:
                # Get current active app
                app_info = self._get_active_app()
                
                if not app_info:
                    time.sleep(self.interval)
                    continue
                
                app_key = f"{app_info['app_name']}:{app_info['window_title']}"
                
                # Check if app changed
                if app_key != self.current_app:
                    # Calculate duration in previous app
                    duration = None
                    if self.current_app and self.app_start_time:
                        duration = (datetime.now() - self.app_start_time).total_seconds()
                    
                    logger.info(
                        f"App changed: {app_info['app_name']} - {app_info['window_title'][:50]}"
                    )
                    
                    # Trigger callback in event loop
                    if self.loop and not self.loop.is_closed():
                        asyncio.run_coroutine_threadsafe(
                            self.on_app_change(
                                app_info=app_info,
                                previous_app=self.current_app,
                                previous_duration=duration
                            ),
                            self.loop
                        )
                    
                    # Update current app
                    self.current_app = app_key
                    self.app_start_time = datetime.now()
                    
                    # Track session data
                    if app_key not in self.session_data:
                        self.session_data[app_key] = {
                            "total_time": 0,
                            "sessions": 0
                        }
                
                # Sleep
                time.sleep(self.interval)
                
            except Exception as e:
                logger.error(f"Error in app monitor loop: {e}")
                time.sleep(self.interval)
    
    def start(self):
        """Start app monitoring"""
        if self.running:
            logger.warning("App monitor already running")
            return
        
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
        logger.info("App monitor started")
    
    def stop(self):
        """Stop app monitoring"""
        if not self.running:
            return
        
        self.running = False
        if self.thread:
            self.thread.join(timeout=5)
        
        logger.info("App monitor stopped")
    
    def is_running(self) -> bool:
        """Check if monitor is running"""
        return self.running and self.thread and self.thread.is_alive()
    
    def get_session_stats(self) -> Dict:
        """Get session statistics
        
        Returns:
            Dict with session stats
        """
        return self.session_data.copy()

