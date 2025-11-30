"""Windows idle detection"""
import ctypes
from ctypes import wintypes
from typing import Callable
import asyncio
from loguru import logger
from datetime import datetime, timedelta


class IdleDetector:
    """Windows idle time detector"""
    
    def __init__(
        self,
        idle_threshold: int = 300,
        check_interval: int = 60,
        on_idle: Callable = None
    ):
        """Initialize idle detector
        
        Args:
            idle_threshold: Idle threshold in seconds
            check_interval: Check interval in seconds
            on_idle: Callback when idle detected
        """
        self.idle_threshold = idle_threshold
        self.check_interval = check_interval
        self.on_idle = on_idle
        self.running = False
        self.task = None
        
        logger.info(
            f"IdleDetector initialized (threshold: {idle_threshold}s, "
            f"interval: {check_interval}s)"
        )
    
    def get_idle_time(self) -> float:
        """Get system idle time in seconds
        
        Returns:
            Idle time in seconds
        """
        try:
            class LASTINPUTINFO(ctypes.Structure):
                _fields_ = [
                    ('cbSize', ctypes.c_uint),
                    ('dwTime', ctypes.c_uint)
                ]
            
            lii = LASTINPUTINFO()
            lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
            
            ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
            
            millis = ctypes.windll.kernel32.GetTickCount() - lii.dwTime
            return millis / 1000.0
        except Exception as e:
            logger.error(f"Failed to get idle time: {e}")
            return 0.0
    
    def is_idle(self) -> bool:
        """Check if system is idle
        
        Returns:
            True if idle
        """
        return self.get_idle_time() >= self.idle_threshold
    
    async def _monitor_loop(self):
        """Main monitoring loop"""
        was_idle = False
        
        while self.running:
            try:
                idle_time = self.get_idle_time()
                is_idle = idle_time >= self.idle_threshold
                
                # Idle state changed
                if is_idle and not was_idle:
                    logger.info(f"System idle detected ({idle_time:.0f}s)")
                    
                    if self.on_idle:
                        await self.on_idle(idle_time)
                
                was_idle = is_idle
                
                # Wait before next check
                await asyncio.sleep(self.check_interval)
                
            except Exception as e:
                logger.error(f"Error in idle monitor: {e}")
                await asyncio.sleep(self.check_interval)
    
    def start(self):
        """Start idle monitoring"""
        if self.running:
            logger.warning("IdleDetector already running")
            return
        
        self.running = True
        self.task = asyncio.create_task(self._monitor_loop())
        logger.info("IdleDetector started")
    
    async def stop(self):
        """Stop idle monitoring"""
        if not self.running:
            return
        
        self.running = False
        
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        
        logger.info("IdleDetector stopped")

