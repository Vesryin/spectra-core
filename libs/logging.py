"""
Logging utilities for Spectra Core.

This module provides structured logging capabilities with different
output formats and log levels.
"""

import logging
import json
import sys
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path


class SpectraFormatter(logging.Formatter):
    """Custom formatter for Spectra logs."""
    
    def __init__(self, format_type: str = "standard"):
        """Initialize formatter.
        
        Args:
            format_type: Either 'standard', 'json', or 'detailed'
        """
        self.format_type = format_type
        
        if format_type == "json":
            super().__init__()
        elif format_type == "detailed":
            fmt = "[%(asctime)s] %(levelname)-8s %(name)s:%(lineno)d - %(message)s"
            super().__init__(fmt, datefmt="%Y-%m-%d %H:%M:%S")
        else:  # standard
            fmt = "%(asctime)s - %(levelname)s - %(message)s"
            super().__init__(fmt, datefmt="%H:%M:%S")
    
    def format(self, record: logging.LogRecord) -> str:
        """Format the log record."""
        if self.format_type == "json":
            log_entry = {
                "timestamp": datetime.fromtimestamp(record.created).isoformat(),
                "level": record.levelname,
                "logger": record.name,
                "message": record.getMessage(),
                "module": record.module,
                "function": record.funcName,
                "line": record.lineno
            }
            
            # Add exception info if present
            if record.exc_info:
                log_entry["exception"] = self.formatException(record.exc_info)
            
            # Add extra fields
            for key, value in record.__dict__.items():
                if key not in ["name", "msg", "args", "levelname", "levelno", "pathname",
                              "filename", "module", "lineno", "funcName", "created", "msecs",
                              "relativeCreated", "thread", "threadName", "processName",
                              "process", "getMessage", "exc_info", "exc_text", "stack_info"]:
                    log_entry[key] = value
            
            return json.dumps(log_entry)
        else:
            return super().format(record)


class SpectraLogger:
    """Enhanced logger for Spectra Core."""
    
    def __init__(self, name: str, level: str = "INFO", 
                 log_file: Optional[str] = None,
                 format_type: str = "standard"):
        """Initialize logger.
        
        Args:
            name: Logger name
            level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Optional file to write logs to
            format_type: Format type ('standard', 'json', 'detailed')
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(SpectraFormatter(format_type))
        self.logger.addHandler(console_handler)
        
        # File handler if specified
        if log_file:
            file_path = Path(log_file)
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            file_handler = logging.FileHandler(file_path)
            file_handler.setFormatter(SpectraFormatter("json"))  # Always use JSON for files
            self.logger.addHandler(file_handler)
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self.logger.debug(message, extra=kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self.logger.info(message, extra=kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self.logger.warning(message, extra=kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        self.logger.error(message, extra=kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        self.logger.critical(message, extra=kwargs)
    
    def log_api_call(self, provider: str, model: str, tokens_used: int, 
                     duration: float, success: bool = True):
        """Log API call metrics."""
        self.info(
            f"API call to {provider}",
            provider=provider,
            model=model,
            tokens_used=tokens_used,
            duration_ms=duration * 1000,
            success=success,
            event_type="api_call"
        )
    
    def log_memory_operation(self, operation: str, memory_type: str, 
                           entries_count: int, duration: float):
        """Log memory operation metrics."""
        self.info(
            f"Memory {operation}",
            operation=operation,
            memory_type=memory_type,
            entries_count=entries_count,
            duration_ms=duration * 1000,
            event_type="memory_operation"
        )
    
    def log_template_render(self, template_name: str, variables: Dict[str, Any],
                          duration: float):
        """Log template rendering."""
        self.debug(
            f"Rendered template: {template_name}",
            template_name=template_name,
            variable_count=len(variables),
            duration_ms=duration * 1000,
            event_type="template_render"
        )


# Global logger instance
_logger: Optional[SpectraLogger] = None


def get_logger(name: str = "spectra") -> SpectraLogger:
    """Get or create a logger instance."""
    global _logger
    
    if _logger is None:
        # Try to get config for logger settings
        try:
            from libs.config import get_config
            config = get_config()
            _logger = SpectraLogger(
                name=name,
                level=config.log_level,
                log_file=config.log_file
            )
        except ImportError:
            # Fallback if config not available
            _logger = SpectraLogger(name=name)
    
    return _logger


def setup_logging(level: str = "INFO", log_file: Optional[str] = None,
                 format_type: str = "standard") -> SpectraLogger:
    """Setup global logging configuration."""
    global _logger
    _logger = SpectraLogger("spectra", level, log_file, format_type)
    return _logger
