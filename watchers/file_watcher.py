"""File system watcher using watchdog"""
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from typing import List, Callable, Set, Optional
from pathlib import Path
from loguru import logger
import asyncio
import hashlib
import json
import threading


class EchoFileHandler(FileSystemEventHandler):
    """File event handler for ECHO"""
    
    def __init__(
        self,
        extensions: List[str],
        ignore_patterns: List[str],
        on_file_change: Callable,
        loop: Optional[asyncio.AbstractEventLoop] = None
    ):
        """Initialize file handler
        
        Args:
            extensions: File extensions to watch
            ignore_patterns: Patterns to ignore
            on_file_change: Callback for file changes
            loop: Event loop to use for async callbacks
        """
        self.extensions = extensions
        self.ignore_patterns = ignore_patterns
        self.on_file_change = on_file_change
        self.file_hashes = {}  # Track file hashes to detect actual changes
        self.loop = loop  # Event loop for async callbacks
        
        logger.info(
            f"FileHandler initialized (extensions: {extensions}, "
            f"ignoring: {ignore_patterns})"
        )
    
    def _should_process(self, path: str) -> bool:
        """Check if file should be processed
        
        Args:
            path: File path
            
        Returns:
            True if should process
        """
        path_obj = Path(path)
        path_str = str(path_obj).lower().replace('\\', '/')
        
        # Check extension
        if self.extensions and path_obj.suffix not in self.extensions:
            return False
        
        # Check ignore patterns (support wildcards and directory names)
        for pattern in self.ignore_patterns:
            pattern_lower = pattern.lower().replace('\\', '/')
            # Remove wildcards for simple matching
            pattern_clean = pattern_lower.replace('*', '').replace('/', '')
            
            # Check if pattern appears anywhere in path
            if pattern_clean in path_str:
                return False
        
        return True
    
    def _get_file_hash(self, path: str) -> str:
        """Get file content hash
        
        Args:
            path: File path
            
        Returns:
            MD5 hash of file
        """
        try:
            with open(path, 'rb') as f:
                return hashlib.md5(f.read()).hexdigest()
        except Exception as e:
            logger.warning(f"Failed to hash {path}: {e}")
            return ""
    
    def on_created(self, event: FileSystemEvent):
        """Handle file creation"""
        if event.is_directory:
            return
        
        if not self._should_process(event.src_path):
            return
        
        logger.info(f"File created: {event.src_path}")
        
        # Store hash
        self.file_hashes[event.src_path] = self._get_file_hash(event.src_path)
        
        # Trigger callback in event loop (thread-safe)
        if self.loop and not self.loop.is_closed():
            asyncio.run_coroutine_threadsafe(
                self.on_file_change("created", event.src_path),
                self.loop
            )
    
    def on_modified(self, event: FileSystemEvent):
        """Handle file modification"""
        if event.is_directory:
            return
        
        if not self._should_process(event.src_path):
            return
        
        # Check if content actually changed
        new_hash = self._get_file_hash(event.src_path)
        old_hash = self.file_hashes.get(event.src_path)
        
        if new_hash == old_hash:
            return  # Content didn't change
        
        logger.info(f"File modified: {event.src_path}")
        
        # Update hash
        self.file_hashes[event.src_path] = new_hash
        
        # Trigger callback in event loop (thread-safe)
        if self.loop and not self.loop.is_closed():
            asyncio.run_coroutine_threadsafe(
                self.on_file_change("modified", event.src_path),
                self.loop
            )
    
    def on_deleted(self, event: FileSystemEvent):
        """Handle file deletion"""
        if event.is_directory:
            return
        
        if not self._should_process(event.src_path):
            return
        
        logger.info(f"File deleted: {event.src_path}")
        
        # Remove hash
        self.file_hashes.pop(event.src_path, None)
        
        # Trigger callback in event loop (thread-safe)
        if self.loop and not self.loop.is_closed():
            asyncio.run_coroutine_threadsafe(
                self.on_file_change("deleted", event.src_path),
                self.loop
            )


class FileWatcher:
    """File system watcher"""
    
    def __init__(
        self,
        watch_paths: List[str],
        extensions: List[str],
        ignore_patterns: List[str],
        on_file_change: Callable,
        loop: Optional[asyncio.AbstractEventLoop] = None
    ):
        """Initialize file watcher
        
        Args:
            watch_paths: Paths to watch
            extensions: File extensions to watch
            ignore_patterns: Patterns to ignore
            on_file_change: Callback for file changes
            loop: Event loop to use for async callbacks
        """
        self.watch_paths = watch_paths
        self.extensions = extensions
        self.ignore_patterns = ignore_patterns
        self.on_file_change = on_file_change
        self.loop = loop
        
        self.observer = Observer()
        self.handler = EchoFileHandler(
            extensions=extensions,
            ignore_patterns=ignore_patterns,
            on_file_change=on_file_change,
            loop=loop
        )
        
        # Schedule observers
        for path in watch_paths:
            path_obj = Path(path)
            if path_obj.exists():
                self.observer.schedule(
                    self.handler,
                    str(path_obj),
                    recursive=True
                )
                logger.info(f"Watching: {path}")
            else:
                logger.warning(f"Path does not exist: {path}")
    
    def start(self):
        """Start watching"""
        self.observer.start()
        logger.info("FileWatcher started")
    
    def stop(self):
        """Stop watching"""
        self.observer.stop()
        self.observer.join()
        logger.info("FileWatcher stopped")
    
    def is_alive(self) -> bool:
        """Check if watcher is running
        
        Returns:
            True if running
        """
        return self.observer.is_alive()

