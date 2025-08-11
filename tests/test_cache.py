"""
Tests for caching utilities.
"""

import pytest
import tempfile
import time
from pathlib import Path
from libs.cache import (
    MemoryCacheBackend, 
    FileCacheBackend, 
    SpectraCache,
    cached
)


class TestMemoryCacheBackend:
    """Test MemoryCacheBackend class."""
    
    def test_set_and_get(self):
        """Test basic set and get operations."""
        cache = MemoryCacheBackend()
        
        cache.set("key1", "value1")
        assert cache.get("key1") == "value1"
        
        cache.set("key2", {"nested": "data"})
        assert cache.get("key2") == {"nested": "data"}
    
    def test_get_nonexistent(self):
        """Test getting non-existent key returns None."""
        cache = MemoryCacheBackend()
        assert cache.get("nonexistent") is None
    
    def test_exists(self):
        """Test exists method."""
        cache = MemoryCacheBackend()
        
        assert not cache.exists("key1")
        cache.set("key1", "value1")
        assert cache.exists("key1")
    
    def test_delete(self):
        """Test delete operation."""
        cache = MemoryCacheBackend()
        
        cache.set("key1", "value1")
        assert cache.exists("key1")
        
        cache.delete("key1")
        assert not cache.exists("key1")
        assert cache.get("key1") is None
    
    def test_clear(self):
        """Test clear operation."""
        cache = MemoryCacheBackend()
        
        cache.set("key1", "value1")
        cache.set("key2", "value2")
        assert cache.exists("key1")
        assert cache.exists("key2")
        
        cache.clear()
        assert not cache.exists("key1")
        assert not cache.exists("key2")
    
    def test_ttl_expiration(self):
        """Test TTL expiration."""
        cache = MemoryCacheBackend()
        
        # Set with very short TTL
        cache.set("key1", "value1", ttl=0.1)  # 0.1 seconds
        assert cache.get("key1") == "value1"
        
        # Wait for expiration
        time.sleep(0.2)
        assert cache.get("key1") is None
        assert not cache.exists("key1")


class TestFileCacheBackend:
    """Test FileCacheBackend class."""
    
    def test_set_and_get(self):
        """Test basic set and get operations."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache = FileCacheBackend(temp_dir)
            
            cache.set("key1", "value1")
            assert cache.get("key1") == "value1"
            
            cache.set("key2", {"nested": "data"})
            assert cache.get("key2") == {"nested": "data"}
    
    def test_get_nonexistent(self):
        """Test getting non-existent key returns None."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache = FileCacheBackend(temp_dir)
            assert cache.get("nonexistent") is None
    
    def test_exists(self):
        """Test exists method."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache = FileCacheBackend(temp_dir)
            
            assert not cache.exists("key1")
            cache.set("key1", "value1")
            assert cache.exists("key1")
    
    def test_delete(self):
        """Test delete operation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache = FileCacheBackend(temp_dir)
            
            cache.set("key1", "value1")
            assert cache.exists("key1")
            
            cache.delete("key1")
            assert not cache.exists("key1")
            assert cache.get("key1") is None
    
    def test_clear(self):
        """Test clear operation."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache = FileCacheBackend(temp_dir)
            
            cache.set("key1", "value1")
            cache.set("key2", "value2")
            assert cache.exists("key1")
            assert cache.exists("key2")
            
            cache.clear()
            assert not cache.exists("key1")
            assert not cache.exists("key2")
    
    def test_ttl_expiration(self):
        """Test TTL expiration."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache = FileCacheBackend(temp_dir)
            
            # Set with very short TTL
            cache.set("key1", "value1", ttl=0.1)  # 0.1 seconds
            assert cache.get("key1") == "value1"
            
            # Wait for expiration
            time.sleep(0.2)
            assert cache.get("key1") is None
            assert not cache.exists("key1")
    
    def test_persistence(self):
        """Test that cache persists across instances."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # First instance
            cache1 = FileCacheBackend(temp_dir)
            cache1.set("persistent_key", "persistent_value")
            
            # Second instance
            cache2 = FileCacheBackend(temp_dir)
            assert cache2.get("persistent_key") == "persistent_value"
    
    def test_get_stats(self):
        """Test cache statistics."""
        with tempfile.TemporaryDirectory() as temp_dir:
            cache = FileCacheBackend(temp_dir)
            
            cache.set("key1", "value1")
            cache.set("key2", "value2")
            
            stats = cache.get_stats()
            assert stats["total_entries"] == 2
            assert stats["expired_entries"] == 0
            assert stats["total_size_bytes"] > 0
            assert temp_dir in stats["cache_directory"]


class TestSpectraCache:
    """Test SpectraCache class."""
    
    def test_make_key(self):
        """Test cache key generation."""
        cache = SpectraCache(MemoryCacheBackend())
        
        # Simple key
        key1 = cache._make_key("prefix", "arg1", "arg2")
        assert key1 == "prefix:arg1:arg2"
        
        # Key with kwargs
        key2 = cache._make_key("prefix", param1="value1", param2="value2")
        assert "prefix" in key2
        assert "param1=value1" in key2
        assert "param2=value2" in key2
        
        # Mixed args and kwargs
        key3 = cache._make_key("prefix", "arg1", param1="value1")
        assert "prefix:arg1" in key3
        assert "param1=value1" in key3
    
    def test_set_get_with_prefix(self):
        """Test set and get with prefix."""
        cache = SpectraCache(MemoryCacheBackend())
        
        cache.set("test", "cached_value", arg1="value1", arg2="value2")
        result = cache.get("test", arg1="value1", arg2="value2")
        assert result == "cached_value"
        
        # Different args should return None
        result = cache.get("test", arg1="different", arg2="value2")
        assert result is None
    
    def test_delete_with_prefix(self):
        """Test delete with prefix."""
        cache = SpectraCache(MemoryCacheBackend())
        
        cache.set("test", "cached_value", arg1="value1")
        assert cache.exists("test", arg1="value1")
        
        cache.delete("test", arg1="value1")
        assert not cache.exists("test", arg1="value1")
    
    def test_default_ttl(self):
        """Test default TTL functionality."""
        cache = SpectraCache(MemoryCacheBackend(), default_ttl=0.1)
        
        cache.set("test", "value", "arg1")
        assert cache.get("test", "arg1") == "value"
        
        # Wait for expiration
        time.sleep(0.2)
        assert cache.get("test", "arg1") is None


class TestCachedDecorator:
    """Test the @cached decorator."""
    
    def test_basic_caching(self):
        """Test basic function caching."""
        call_count = 0
        
        @cached("test_func")
        def test_function(x):
            nonlocal call_count
            call_count += 1
            return x * 2
        
        # First call
        result1 = test_function(5)
        assert result1 == 10
        assert call_count == 1
        
        # Second call with same args - should use cache
        result2 = test_function(5)
        assert result2 == 10
        assert call_count == 1  # Not incremented
        
        # Different args - should call function
        result3 = test_function(10)
        assert result3 == 20
        assert call_count == 2
    
    def test_caching_with_kwargs(self):
        """Test caching with keyword arguments."""
        call_count = 0
        
        @cached("test_func_kwargs")
        def test_function(x, multiplier=2):
            nonlocal call_count
            call_count += 1
            return x * multiplier
        
        # First call
        result1 = test_function(5, multiplier=3)
        assert result1 == 15
        assert call_count == 1
        
        # Same call - should use cache
        result2 = test_function(5, multiplier=3)
        assert result2 == 15
        assert call_count == 1
        
        # Different kwargs - should call function
        result3 = test_function(5, multiplier=4)
        assert result3 == 20
        assert call_count == 2
    
    def test_caching_with_ttl(self):
        """Test caching with TTL."""
        call_count = 0
        
        @cached("test_func_ttl", ttl=0.1)
        def test_function(x):
            nonlocal call_count
            call_count += 1
            return x * 2
        
        # First call
        result1 = test_function(5)
        assert result1 == 10
        assert call_count == 1
        
        # Immediate second call - should use cache
        result2 = test_function(5)
        assert result2 == 10
        assert call_count == 1
        
        # Wait for expiration and call again
        time.sleep(0.2)
        result3 = test_function(5)
        assert result3 == 10
        assert call_count == 2  # Function called again
