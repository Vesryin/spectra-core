"""
Configuration and Utilities Example

This example demonstrates how to use Spectra's configuration management,
logging, and caching utilities.
"""

import time
import os
from libs import (
    SpectraConfig, 
    ConfigManager,
    get_logger,
    setup_logging,
    get_cache,
    cached
)


@cached("expensive_computation", ttl=60)  # Cache for 1 minute
def expensive_computation(n: int) -> int:
    """Simulate an expensive computation."""
    print(f"Computing factorial of {n}...")
    time.sleep(1)  # Simulate work
    
    result = 1
    for i in range(1, n + 1):
        result *= i
    
    return result


def main():
    """Run the configuration and utilities example."""
    print("Spectra AI Configuration and Utilities Example\n")
    
    # 1. Configuration Management
    print("=" * 80)
    print("Configuration Management")
    print("=" * 80)
    
    # Create a config from environment variables
    config = SpectraConfig.from_env()
    print(f"Default config loaded:")
    print(f"  OpenAI Model: {config.openai.model}")
    print(f"  Claude Model: {config.claude.model}")
    print(f"  Log Level: {config.log_level}")
    print(f"  Cache Enabled: {config.enable_cache}")
    
    # Update some settings
    config.openai.model = "gpt-4"
    config.memory.max_conversation_length = 50
    config.log_level = "DEBUG"
    
    print(f"\nUpdated config:")
    print(f"  OpenAI Model: {config.openai.model}")
    print(f"  Max Conversation Length: {config.memory.max_conversation_length}")
    print(f"  Log Level: {config.log_level}")
    
    # Save to file
    config.to_file("example_config.json")
    print(f"\nConfiguration saved to example_config.json")
    
    # Load from file
    loaded_config = SpectraConfig.from_file("example_config.json")
    print(f"Configuration loaded from file - OpenAI Model: {loaded_config.openai.model}")
    
    # Validate configuration
    errors = config.validate()
    if errors:
        print(f"Configuration errors: {errors}")
    else:
        print("Configuration is valid!")
    
    # 2. Logging
    print("\n" + "=" * 80)
    print("Logging Examples")
    print("=" * 80)
    
    # Setup logging with different formats
    logger = setup_logging(level="INFO", format_type="detailed")
    
    # Basic logging
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.debug("This debug message won't show (level is INFO)")
    
    # Structured logging with extra fields
    logger.info("User action performed", 
                user_id="12345", 
                action="create_document", 
                duration_ms=150)
    
    # Log API call
    logger.log_api_call(
        provider="openai",
        model="gpt-4",
        tokens_used=150,
        duration=0.5,
        success=True
    )
    
    # Log memory operation
    logger.log_memory_operation(
        operation="search",
        memory_type="vector",
        entries_count=5,
        duration=0.1
    )
    
    # 3. Caching
    print("\n" + "=" * 80)
    print("Caching Examples")
    print("=" * 80)
    
    cache = get_cache()
    
    # Manual cache operations
    print("Manual cache operations:")
    cache.set("example", "Hello, World!", 30)  # Cache for 30 seconds
    
    cached_value = cache.get("example")
    print(f"Retrieved from cache: {cached_value}")
    
    # Check if exists
    exists = cache.exists("example")
    print(f"Cache entry exists: {exists}")
    
    # Cached function decorator
    print("\nCached function examples:")
    
    # First call - will compute and cache
    start_time = time.time()
    result1 = expensive_computation(5)
    duration1 = time.time() - start_time
    print(f"First call result: {result1} (took {duration1:.2f} seconds)")
    
    # Second call - will use cache
    start_time = time.time()
    result2 = expensive_computation(5)
    duration2 = time.time() - start_time
    print(f"Second call result: {result2} (took {duration2:.2f} seconds)")
    
    # Different parameter - will compute again
    start_time = time.time()
    result3 = expensive_computation(6)
    duration3 = time.time() - start_time
    print(f"Different param result: {result3} (took {duration3:.2f} seconds)")
    
    # 4. Configuration Manager
    print("\n" + "=" * 80)
    print("Configuration Manager")
    print("=" * 80)
    
    # Use config manager for global config
    config_manager = ConfigManager("spectra_global.json")
    
    # Update global config
    config_manager.update_config(log_level="WARNING")
    print(f"Updated global log level: {config_manager.config.log_level}")
    
    # Save global config
    config_manager.save_config()
    print("Global configuration saved")
    
    # Show some statistics
    if hasattr(cache.backend, 'get_stats'):
        stats = cache.backend.get_stats()
        print(f"\nCache statistics:")
        for key, value in stats.items():
            print(f"  {key}: {value}")
    
    print("\n" + "=" * 80)
    print("Example completed!")
    print("Check the generated files:")
    print("  - example_config.json")
    print("  - spectra_global.json")
    print("  - .spectra_cache/ directory")
    print("=" * 80)


if __name__ == "__main__":
    main()
