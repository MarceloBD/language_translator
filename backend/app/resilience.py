"""
Resilience patterns: Circuit Breaker and Retry with Exponential Backoff.

Implements Netflix Hystrix-style patterns for fault tolerance.
"""

import asyncio
from typing import Callable, Optional, Any, Dict
from functools import wraps
from datetime import datetime, timedelta
import logging

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log,
    after_log
)


logger = logging.getLogger(__name__)


# ============================================
# CIRCUIT BREAKER
# ============================================

class CircuitBreakerState:
    """Circuit breaker states."""
    CLOSED = "closed"  # Normal operation
    OPEN = "open"      # Failing, reject requests
    HALF_OPEN = "half_open"  # Testing if service recovered


class CircuitBreaker:
    """
    Circuit breaker implementation.
    
    States:
    - CLOSED: Normal operation, requests go through
    - OPEN: Too many failures, reject requests immediately
    - HALF_OPEN: After timeout, try one request to test recovery
    
    Based on Netflix Hystrix pattern.
    """
    
    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        timeout_seconds: int = 60,
        success_threshold: int = 2
    ):
        """
        Initialize circuit breaker.
        
        Args:
            name: Circuit breaker name (for logging)
            failure_threshold: Number of failures before opening
            timeout_seconds: How long to wait in OPEN state
            success_threshold: Successful calls needed to close from HALF_OPEN
        """
        self.name = name
        self.failure_threshold = failure_threshold
        self.timeout_seconds = timeout_seconds
        self.success_threshold = success_threshold
        
        self.state = CircuitBreakerState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time: Optional[datetime] = None
    
    def call(self, func: Callable, *args, **kwargs) -> Any:
        """Execute function through circuit breaker."""
        # Check if we should try again (after timeout)
        if self.state == CircuitBreakerState.OPEN:
            if self._should_attempt_reset():
                logger.info(f"Circuit breaker {self.name}: Attempting reset (HALF_OPEN)")
                self.state = CircuitBreakerState.HALF_OPEN
            else:
                raise CircuitBreakerOpenError(
                    f"Circuit breaker {self.name} is OPEN. "
                    f"Wait {self.timeout_seconds}s before retry."
                )
        
        try:
            # Execute function
            result = func(*args, **kwargs)
            
            # Success!
            self._on_success()
            return result
        
        except Exception as error:
            # Failure
            self._on_failure()
            raise
    
    async def call_async(self, func: Callable, *args, **kwargs) -> Any:
        """Execute async function through circuit breaker."""
        if self.state == CircuitBreakerState.OPEN:
            if self._should_attempt_reset():
                logger.info(f"Circuit breaker {self.name}: Attempting reset (HALF_OPEN)")
                self.state = CircuitBreakerState.HALF_OPEN
            else:
                raise CircuitBreakerOpenError(
                    f"Circuit breaker {self.name} is OPEN. "
                    f"Wait {self.timeout_seconds}s before retry."
                )
        
        try:
            result = await func(*args, **kwargs)
            self._on_success()
            return result
        except Exception as error:
            self._on_failure()
            raise
    
    def _on_success(self):
        """Handle successful call."""
        if self.state == CircuitBreakerState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.success_threshold:
                logger.info(f"Circuit breaker {self.name}: CLOSED (recovered)")
                self.state = CircuitBreakerState.CLOSED
                self.failure_count = 0
                self.success_count = 0
        elif self.state == CircuitBreakerState.CLOSED:
            # Reset failure count on success
            self.failure_count = 0
    
    def _on_failure(self):
        """Handle failed call."""
        self.failure_count += 1
        self.last_failure_time = datetime.now()
        
        if self.state == CircuitBreakerState.HALF_OPEN:
            logger.warning(f"Circuit breaker {self.name}: Failed in HALF_OPEN, reopening")
            self.state = CircuitBreakerState.OPEN
            self.success_count = 0
        elif self.failure_count >= self.failure_threshold:
            logger.error(
                f"Circuit breaker {self.name}: OPEN "
                f"(failures: {self.failure_count}/{self.failure_threshold})"
            )
            self.state = CircuitBreakerState.OPEN
    
    def _should_attempt_reset(self) -> bool:
        """Check if enough time has passed to attempt reset."""
        if self.last_failure_time is None:
            return True
        
        elapsed = datetime.now() - self.last_failure_time
        return elapsed > timedelta(seconds=self.timeout_seconds)
    
    def reset(self):
        """Manually reset circuit breaker."""
        logger.info(f"Circuit breaker {self.name}: Manual reset")
        self.state = CircuitBreakerState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None


class CircuitBreakerOpenError(Exception):
    """Raised when circuit breaker is open."""
    pass


# Global circuit breakers registry
_circuit_breakers: Dict[str, CircuitBreaker] = {}


def get_circuit_breaker(
    name: str,
    failure_threshold: int = 5,
    timeout_seconds: int = 60,
    success_threshold: int = 2
) -> CircuitBreaker:
    """Get or create circuit breaker."""
    if name not in _circuit_breakers:
        _circuit_breakers[name] = CircuitBreaker(
            name=name,
            failure_threshold=failure_threshold,
            timeout_seconds=timeout_seconds,
            success_threshold=success_threshold
        )
    return _circuit_breakers[name]


# ============================================
# DECORATORS
# ============================================

def circuit_breaker(
    name: Optional[str] = None,
    failure_threshold: int = 5,
    timeout_seconds: int = 60,
    success_threshold: int = 2
):
    """
    Circuit breaker decorator.
    
    Usage:
        @circuit_breaker(name="openai", failure_threshold=5, timeout_seconds=60)
        async def call_openai_api():
            return await openai.chat.completions.create(...)
    
    Args:
        name: Circuit breaker name (defaults to function name)
        failure_threshold: Failures before opening (default: 5)
        timeout_seconds: Wait time in OPEN state (default: 60)
        success_threshold: Successes needed to close from HALF_OPEN (default: 2)
    """
    def decorator(func: Callable):
        breaker_name = name or func.__name__
        breaker = get_circuit_breaker(
            breaker_name,
            failure_threshold,
            timeout_seconds,
            success_threshold
        )
        
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            return await breaker.call_async(func, *args, **kwargs)
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            return breaker.call(func, *args, **kwargs)
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    
    return decorator


def with_retry(
    max_attempts: int = 3,
    exponential_backoff: bool = True,
    min_wait: int = 1,
    max_wait: int = 10,
    exceptions: tuple = (Exception,)
):
    """
    Retry decorator with exponential backoff.
    
    Usage:
        @with_retry(max_attempts=3, exponential_backoff=True)
        async def flaky_operation():
            return await external_api_call()
    
    Args:
        max_attempts: Maximum retry attempts (default: 3)
        exponential_backoff: Use exponential backoff (default: True)
        min_wait: Minimum wait seconds (default: 1)
        max_wait: Maximum wait seconds (default: 10)
        exceptions: Tuple of exceptions to retry on (default: all)
    """
    def decorator(func: Callable):
        # Configure retry behavior
        retry_decorator = retry(
            stop=stop_after_attempt(max_attempts),
            wait=wait_exponential(
                multiplier=1,
                min=min_wait,
                max=max_wait
            ) if exponential_backoff else None,
            retry=retry_if_exception_type(exceptions),
            before_sleep=before_sleep_log(logger, logging.WARNING),
            after=after_log(logger, logging.DEBUG)
        )
        
        return retry_decorator(func)
    
    return decorator


# ============================================
# FALLBACK PATTERN
# ============================================

def with_fallback(fallback_value: Any = None, log_error: bool = True):
    """
    Fallback decorator.
    
    Returns fallback value if function fails.
    
    Usage:
        @with_fallback(fallback_value=[])
        async def get_recommendations():
            return await external_recommendation_service()
    
    Args:
        fallback_value: Value to return on failure (default: None)
        log_error: Whether to log errors (default: True)
    """
    def decorator(func: Callable):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as error:
                if log_error:
                    logger.warning(
                        f"Function {func.__name__} failed, using fallback: {error}"
                    )
                return fallback_value
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as error:
                if log_error:
                    logger.warning(
                        f"Function {func.__name__} failed, using fallback: {error}"
                    )
                return fallback_value
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    
    return decorator


# ============================================
# TIMEOUT PATTERN
# ============================================

def with_timeout(seconds: int):
    """
    Timeout decorator.
    
    Raises TimeoutError if function takes too long.
    
    Usage:
        @with_timeout(seconds=30)
        async def slow_operation():
            return await long_running_task()
    
    Args:
        seconds: Timeout in seconds
    """
    def decorator(func: Callable):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await asyncio.wait_for(
                    func(*args, **kwargs),
                    timeout=seconds
                )
            except asyncio.TimeoutError:
                logger.error(f"Function {func.__name__} timed out after {seconds}s")
                raise TimeoutError(
                    f"Operation timed out after {seconds} seconds"
                )
        
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            # Sync functions can't use asyncio.wait_for
            return func
    
    return decorator


# ============================================
# HELPER FUNCTIONS
# ============================================

def get_circuit_breaker_status(name: str) -> Dict[str, Any]:
    """Get circuit breaker status."""
    if name not in _circuit_breakers:
        return {"error": "Circuit breaker not found"}
    
    breaker = _circuit_breakers[name]
    return {
        "name": breaker.name,
        "state": breaker.state,
        "failure_count": breaker.failure_count,
        "success_count": breaker.success_count,
        "last_failure": breaker.last_failure_time.isoformat() if breaker.last_failure_time else None,
        "failure_threshold": breaker.failure_threshold,
        "timeout_seconds": breaker.timeout_seconds
    }


def get_all_circuit_breakers_status() -> Dict[str, Dict[str, Any]]:
    """Get status of all circuit breakers."""
    return {
        name: get_circuit_breaker_status(name)
        for name in _circuit_breakers.keys()
    }


def reset_circuit_breaker(name: str) -> bool:
    """Manually reset a circuit breaker."""
    if name in _circuit_breakers:
        _circuit_breakers[name].reset()
        return True
    return False

