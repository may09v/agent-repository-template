"""Logging utilities and configuration."""

import logging
import logging.config
import sys
from pathlib import Path
from typing import Dict, Any, Optional
import yaml
from datetime import datetime


def setup_logging(config_path: Optional[str] = None, 
                 log_level: str = "INFO",
                 log_file: Optional[str] = None) -> None:
    """Setup logging configuration."""
    
    if config_path and Path(config_path).exists():
        # Load from YAML config file
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        logging.config.dictConfig(config["logging"])
    else:
        # Default configuration
        log_format = "%(asctime)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s - %(message)s"
        
        handlers = [logging.StreamHandler(sys.stdout)]
        
        if log_file:
            handlers.append(logging.FileHandler(log_file, mode='a'))
        
        logging.basicConfig(
            level=getattr(logging, log_level.upper()),
            format=log_format,
            handlers=handlers
        )


class StructuredLogger:
    """Structured logger for better log analysis."""
    
    def __init__(self, name: str):
        self.logger = logging.getLogger(name)
        self.context: Dict[str, Any] = {}
    
    def set_context(self, **kwargs):
        """Set context for all subsequent log messages."""
        self.context.update(kwargs)
    
    def clear_context(self):
        """Clear the current context."""
        self.context.clear()
    
    def _format_message(self, message: str, extra: Dict[str, Any] = None) -> str:
        """Format message with context and extra data."""
        data = {**self.context}
        if extra:
            data.update(extra)
        
        if data:
            context_str = " | ".join(f"{k}={v}" for k, v in data.items())
            return f"{message} | {context_str}"
        return message
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self.logger.debug(self._format_message(message, kwargs))
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self.logger.info(self._format_message(message, kwargs))
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self.logger.warning(self._format_message(message, kwargs))
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        self.logger.error(self._format_message(message, kwargs))
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        self.logger.critical(self._format_message(message, kwargs))


class RequestLogger:
    """Logger for tracking requests and responses."""
    
    def __init__(self, logger_name: str = "request_logger"):
        self.logger = StructuredLogger(logger_name)
    
    def log_request(self, 
                   request_id: str,
                   method: str,
                   endpoint: str,
                   user_id: str = None,
                   **kwargs):
        """Log incoming request."""
        self.logger.info(
            f"Request started",
            request_id=request_id,
            method=method,
            endpoint=endpoint,
            user_id=user_id,
            **kwargs
        )
    
    def log_response(self,
                    request_id: str,
                    status_code: int,
                    response_time_ms: float,
                    **kwargs):
        """Log response."""
        self.logger.info(
            f"Request completed",
            request_id=request_id,
            status_code=status_code,
            response_time_ms=response_time_ms,
            **kwargs
        )
    
    def log_error(self,
                 request_id: str,
                 error: Exception,
                 **kwargs):
        """Log request error."""
        self.logger.error(
            f"Request failed: {str(error)}",
            request_id=request_id,
            error_type=type(error).__name__,
            **kwargs
        )


class LLMLogger:
    """Logger for LLM interactions."""
    
    def __init__(self, logger_name: str = "llm_logger"):
        self.logger = StructuredLogger(logger_name)
    
    def log_request(self,
                   session_id: str,
                   model: str,
                   prompt_length: int,
                   **kwargs):
        """Log LLM request."""
        self.logger.info(
            "LLM request started",
            session_id=session_id,
            model=model,
            prompt_length=prompt_length,
            **kwargs
        )
    
    def log_response(self,
                    session_id: str,
                    model: str,
                    response_length: int,
                    input_tokens: int = None,
                    output_tokens: int = None,
                    response_time_ms: float = None,
                    **kwargs):
        """Log LLM response."""
        self.logger.info(
            "LLM response received",
            session_id=session_id,
            model=model,
            response_length=response_length,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            response_time_ms=response_time_ms,
            **kwargs
        )
    
    def log_error(self,
                 session_id: str,
                 model: str,
                 error: Exception,
                 **kwargs):
        """Log LLM error."""
        self.logger.error(
            f"LLM request failed: {str(error)}",
            session_id=session_id,
            model=model,
            error_type=type(error).__name__,
            **kwargs
        )


# Global logger instances
app_logger = StructuredLogger("app")
request_logger = RequestLogger()
llm_logger = LLMLogger()


def get_logger(name: str) -> StructuredLogger:
    """Get a structured logger instance."""
    return StructuredLogger(name)