"""
Caching utilities for Spectra Core.

This module provides caching capabilities for API responses,
embeddings, and other expensive operations.
"""

import pickle
import json
import hashlib
import time
from typing import Any, Optional, Dict, Tuple
from pathlib import Path
from abc import ABC, abstractmethod


class CacheBackend(ABC):
    """Abstract base class for cache backends."""
    
    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        pass
    
    @abstractmethod
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache."""
        pass
    
    @abstractmethod
    def delete(self, key: str) -> None:
        """Delete value from cache."""
        pass
    
    @abstractmethod
    def clear(self) -> None:
        """Clear all cache entries."""
        pass
    
    @abstractmethod
    def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        pass


class FileCacheBackend(CacheBackend):
    """File-based cache backend."""
    
    def __init__(self, cache_dir: str = ".spectra_cache"):
        """Initialize file cache.
        
        Args:
            cache_dir: Directory to store cache files
        """
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_file = self.cache_dir / "metadata.json"
        
        # Load metadata
        self.metadata = self._load_metadata()
    
    def _load_metadata(self) -> Dict[str, Dict[str, Any]]:
        """Load cache metadata."""
        if self.metadata_file.exists():
            try:
                with open(self.metadata_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                pass
        return {}
    
    def _save_metadata(self) -> None:
        """Save cache metadata."""
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
    
    def _get_cache_path(self, key: str) -> Path:
        """Get cache file path for key."""
        # Use hash to avoid filesystem issues
        key_hash = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{key_hash}.cache"
    
    def _is_expired(self, key: str) -> bool:
        """Check if cache entry is expired."""
        if key not in self.metadata:
            return True
        
        entry_meta = self.metadata[key]
        if "expires_at" not in entry_meta:
            return False  # No expiration
        
        return time.time() > entry_meta["expires_at"]
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not self.exists(key) or self._is_expired(key):
            return None
        
        cache_path = self._get_cache_path(key)
        try:
            with open(cache_path, 'rb') as f:
                return pickle.load(f)
        except (FileNotFoundError, pickle.PickleError):
            # Clean up metadata if file is corrupted
            if key in self.metadata:
                del self.metadata[key]
                self._save_metadata()
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache."""
        cache_path = self._get_cache_path(key)
        
        # Save the value
        with open(cache_path, 'wb') as f:
            pickle.dump(value, f)
        
        # Update metadata
        entry_meta = {
            "created_at": time.time(),
            "size": cache_path.stat().st_size
        }
        
        if ttl is not None:
            entry_meta["expires_at"] = time.time() + ttl
        
        self.metadata[key] = entry_meta
        self._save_metadata()
    
    def delete(self, key: str) -> None:
        """Delete value from cache."""
        cache_path = self._get_cache_path(key)
        
        # Remove file
        if cache_path.exists():
            cache_path.unlink()
        
        # Remove metadata
        if key in self.metadata:
            del self.metadata[key]
            self._save_metadata()
    
    def clear(self) -> None:
        """Clear all cache entries."""
        # Remove all cache files
        for cache_file in self.cache_dir.glob("*.cache"):
            cache_file.unlink()
        
        # Clear metadata
        self.metadata.clear()
        self._save_metadata()
    
    def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        return key in self.metadata and self._get_cache_path(key).exists()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_size = sum(entry.get("size", 0) for entry in self.metadata.values())
        expired_count = sum(1 for key in self.metadata if self._is_expired(key))
        
        return {
            "total_entries": len(self.metadata),
            "expired_entries": expired_count,
            "total_size_bytes": total_size,
            "cache_directory": str(self.cache_dir)
        }


class MemoryCacheBackend(CacheBackend):
    """In-memory cache backend."""
    
    def __init__(self):
        """Initialize memory cache."""
        self.cache: Dict[str, Tuple[Any, Optional[float]]] = {}
    
    def _is_expired(self, key: str) -> bool:
        """Check if cache entry is expired."""
        if key not in self.cache:
            return True
        
        _, expires_at = self.cache[key]
        if expires_at is None:
            return False
        
        return time.time() > expires_at
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not self.exists(key) or self._is_expired(key):
            if key in self.cache:
                del self.cache[key]
            return None
        
        value, _ = self.cache[key]
        return value
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache."""
        expires_at = None
        if ttl is not None:
            expires_at = time.time() + ttl
        
        self.cache[key] = (value, expires_at)
    
    def delete(self, key: str) -> None:
        """Delete value from cache."""
        if key in self.cache:
            del self.cache[key]
    
    def clear(self) -> None:
        """Clear all cache entries."""
        self.cache.clear()
    
    def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        return key in self.cache and not self._is_expired(key)


class SpectraCache:
    """Main cache interface for Spectra Core."""
    
    def __init__(self, backend: Optional[CacheBackend] = None, 
                 default_ttl: Optional[int] = None):
        """Initialize cache.
        
        Args:
            backend: Cache backend to use
            default_ttl: Default time-to-live in seconds
        """
        self.backend = backend or FileCacheBackend()
        self.default_ttl = default_ttl
    
    def _make_key(self, prefix: str, *args, **kwargs) -> str:
        """Create cache key from arguments."""
        key_parts = [prefix]
        
        # Add positional arguments
        for arg in args:
            if isinstance(arg, (str, int, float, bool)):
                key_parts.append(str(arg))
            else:
                # Hash complex objects
                key_parts.append(hashlib.md5(str(arg).encode()).hexdigest()[:8])
        
        # Add keyword arguments
        for key, value in sorted(kwargs.items()):
            if isinstance(value, (str, int, float, bool)):
                key_parts.append(f"{key}={value}")
            else:
                # Hash complex objects
                key_parts.append(f"{key}={hashlib.md5(str(value).encode()).hexdigest()[:8]}")
        
        return ":".join(key_parts)
    
    def get(self, prefix: str, *args, **kwargs) -> Optional[Any]:
        """Get cached value."""
        key = self._make_key(prefix, *args, **kwargs)
        return self.backend.get(key)
    
    def set(self, prefix: str, value: Any, ttl: Optional[int] = None, 
            *args, **kwargs) -> None:
        """Set cached value."""
        key = self._make_key(prefix, *args, **kwargs)
        actual_ttl = ttl if ttl is not None else self.default_ttl
        self.backend.set(key, value, actual_ttl)
    
    def delete(self, prefix: str, *args, **kwargs) -> None:
        """Delete cached value."""
        key = self._make_key(prefix, *args, **kwargs)
        self.backend.delete(key)
    
    def clear(self) -> None:
        """Clear all cache entries."""
        self.backend.clear()
    
    def exists(self, prefix: str, *args, **kwargs) -> bool:
        """Check if cached value exists."""
        key = self._make_key(prefix, *args, **kwargs)
        return self.backend.exists(key)


# Global cache instance
_cache: Optional[SpectraCache] = None


def get_cache() -> SpectraCache:
    """Get global cache instance."""
    global _cache
    
    if _cache is None:
        try:
            from libs.config import get_config
            config = get_config()
            
            if config.enable_cache:
                backend = FileCacheBackend(config.cache_directory)
                _cache = SpectraCache(backend, config.cache_ttl)
            else:
                _cache = SpectraCache(MemoryCacheBackend())
        except ImportError:
            # Fallback if config not available
            _cache = SpectraCache()
    
    return _cache


def cached(prefix: str, ttl: Optional[int] = None):
    """Decorator for caching function results."""
    def decorator(func):
        def wrapper(*args, **kwargs):
            cache = get_cache()
            
            # Try to get from cache
            result = cache.get(prefix, *args, **kwargs)
            if result is not None:
                return result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(prefix, result, ttl, *args, **kwargs)
            
            return result
        return wrapper
    return decorator
