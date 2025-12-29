"""
Performance optimization utilities.

This module provides:
1. Caching for frequently accessed data
2. Background task queue for async logging
3. Batch operations
4. Connection pooling optimization
"""

from functools import lru_cache, wraps
from typing import Dict, List, Any, Callable, Optional
import asyncio
from datetime import datetime, timedelta
from collections import deque
import time

from .config import get_settings, PLANS, CREDIT_PACKS
from .utils.languages import SUPPORTED_LANGUAGES


# ============================================
# CACHING LAYER
# ============================================

class CacheEntry:
    """Cache entry with TTL."""
    def __init__(self, value: Any, ttl_seconds: int):
        self.value = value
        self.expires_at = datetime.now() + timedelta(seconds=ttl_seconds)
    
    def is_expired(self) -> bool:
        return datetime.now() > self.expires_at


class TTLCache:
    """Simple TTL cache for frequently accessed data."""
    
    def __init__(self):
        self._cache: Dict[str, CacheEntry] = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired."""
        entry = self._cache.get(key)
        if entry and not entry.is_expired():
            return entry.value
        elif entry:
            # Clean up expired entry
            del self._cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl_seconds: int = 300):
        """Set value in cache with TTL."""
        self._cache[key] = CacheEntry(value, ttl_seconds)
    
    def delete(self, key: str):
        """Delete value from cache."""
        if key in self._cache:
            del self._cache[key]
    
    def clear(self):
        """Clear all cache."""
        self._cache.clear()


# Global cache instance
_cache = TTLCache()


def cache_with_ttl(ttl_seconds: int = 300):
    """
    Decorator to cache function results with TTL.
    
    Args:
        ttl_seconds: Time to live in seconds (default: 5 minutes)
    """
    def decorator(func: Callable):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            # Create cache key from function name and args
            cache_key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            
            # Try to get from cache
            cached_value = _cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            # Call function and cache result
            result = await func(*args, **kwargs)
            _cache.set(cache_key, result, ttl_seconds)
            return result
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            cache_key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            cached_value = _cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            result = func(*args, **kwargs)
            _cache.set(cache_key, result, ttl_seconds)
            return result
        
        # Return appropriate wrapper based on function type
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        return sync_wrapper
    
    return decorator


# ============================================
# PRE-CACHED DATA
# ============================================

@lru_cache(maxsize=1)
def get_cached_languages() -> List[Dict[str, str]]:
    """
    Get supported languages (cached).
    
    Languages rarely change, so cache permanently using lru_cache.
    """
    return SUPPORTED_LANGUAGES


@lru_cache(maxsize=1)
def get_cached_plans() -> Dict[str, Dict]:
    """
    Get subscription plans (cached).
    
    Plans rarely change, cache permanently.
    """
    return PLANS.copy()


@lru_cache(maxsize=1)
def get_cached_credit_packs() -> Dict[str, Dict]:
    """
    Get credit packs (cached).
    
    Credit packs rarely change, cache permanently.
    """
    return CREDIT_PACKS.copy()


# ============================================
# BACKGROUND TASK QUEUE
# ============================================

class BackgroundTaskQueue:
    """
    Queue for background tasks that don't need to block request/response.
    
    Use this for:
    - Analytics logging
    - Non-critical metrics
    - Async notifications
    """
    
    def __init__(self, max_queue_size: int = 1000):
        self._queue: deque = deque(maxlen=max_queue_size)
        self._processing = False
        self._batch_size = 10
        self._batch_interval = 5.0  # seconds
    
    def enqueue(self, task: Callable, *args, **kwargs):
        """Add task to queue."""
        self._queue.append((task, args, kwargs))
    
    async def process_queue(self):
        """Process queued tasks in batches."""
        if self._processing:
            return  # Already processing
        
        self._processing = True
        
        try:
            while self._queue:
                # Process batch
                batch = []
                for _ in range(min(self._batch_size, len(self._queue))):
                    if self._queue:
                        batch.append(self._queue.popleft())
                
                # Execute batch
                tasks = []
                for task, args, kwargs in batch:
                    try:
                        if asyncio.iscoroutinefunction(task):
                            tasks.append(task(*args, **kwargs))
                        else:
                            # Run sync function in executor
                            tasks.append(asyncio.get_event_loop().run_in_executor(
                                None, task, *args, **kwargs
                            ))
                    except Exception:
                        pass  # Ignore individual task failures
                
                # Wait for batch to complete
                if tasks:
                    await asyncio.gather(*tasks, return_exceptions=True)
                
                # Small delay between batches
                if self._queue:
                    await asyncio.sleep(0.1)
        
        finally:
            self._processing = False
    
    def size(self) -> int:
        """Get current queue size."""
        return len(self._queue)


# Global task queue
_task_queue = BackgroundTaskQueue()


def enqueue_background_task(task: Callable, *args, **kwargs):
    """
    Enqueue a task to be processed in the background.
    
    Use this for non-critical operations that don't need to block
    the request/response cycle.
    
    Examples:
        - Analytics logging
        - Metrics recording
        - Notifications
    
    Args:
        task: Callable (sync or async function)
        *args: Positional arguments
        **kwargs: Keyword arguments
    """
    _task_queue.enqueue(task, *args, **kwargs)


async def process_background_tasks():
    """Process all queued background tasks. Call this periodically."""
    await _task_queue.process_queue()


def get_queue_size() -> int:
    """Get current background task queue size."""
    return _task_queue.size()


# ============================================
# BATCH OPERATIONS
# ============================================

class BatchLogger:
    """
    Batch logger for efficient database writes.
    
    Instead of writing one log at a time, accumulate logs
    and write them in batches.
    """
    
    def __init__(self, batch_size: int = 50, flush_interval: float = 10.0):
        self._api_analytics: List[Dict] = []
        self._system_metrics: List[Dict] = []
        self._batch_size = batch_size
        self._flush_interval = flush_interval
        self._last_flush = time.time()
    
    def add_api_analytics(self, data: Dict):
        """Add API analytics data to batch."""
        self._api_analytics.append(data)
    
    def add_system_metric(self, data: Dict):
        """Add system metric to batch."""
        self._system_metrics.append(data)
    
    def should_flush(self) -> bool:
        """Check if batch should be flushed."""
        return (
            len(self._api_analytics) >= self._batch_size or
            len(self._system_metrics) >= self._batch_size or
            (time.time() - self._last_flush) > self._flush_interval
        )
    
    async def flush(self):
        """Flush all batched data to database."""
        from .repositories import monitoring_repository
        
        if not self._api_analytics and not self._system_metrics:
            return
        
        try:
            # Flush API analytics via repository
            if self._api_analytics:
                monitoring_repository.batch_insert_api_analytics(self._api_analytics)
                self._api_analytics.clear()
            
            # Flush system metrics via repository
            if self._system_metrics:
                monitoring_repository.batch_insert_system_metrics(self._system_metrics)
                self._system_metrics.clear()
            
            self._last_flush = time.time()
        
        except Exception:
            # If flush fails, clear buffers to prevent memory issues
            self._api_analytics.clear()
            self._system_metrics.clear()


# Global batch logger
_batch_logger = BatchLogger()


def add_to_batch_api_analytics(
    endpoint: str,
    method: str,
    status_code: int,
    response_time_ms: int,
    user_id_hash: Optional[str] = None,
    ip_address_hash: Optional[str] = None,
    user_agent: Optional[str] = None,
    referer: Optional[str] = None,
    client_version: Optional[str] = None,
    client_platform: Optional[str] = None
):
    """Add API analytics to batch instead of writing immediately."""
    _batch_logger.add_api_analytics({
        'endpoint': endpoint,
        'method': method,
        'status_code': status_code,
        'response_time_ms': response_time_ms,
        'user_id_hash': user_id_hash,
        'ip_address_hash': ip_address_hash,
        'user_agent': user_agent[:255] if user_agent else None,
        'referer': referer[:255] if referer else None,
        'client_version': client_version[:50] if client_version else None,
        'client_platform': client_platform[:50] if client_platform else None
    })


def add_to_batch_system_metric(
    metric_name: str,
    metric_value: float,
    metric_unit: str = "count",
    endpoint: Optional[str] = None,
    user_id_hash: Optional[str] = None,
    tags: Optional[Dict] = None
):
    """Add system metric to batch instead of writing immediately."""
    _batch_logger.add_system_metric({
        'metric_name': metric_name,
        'metric_value': metric_value,
        'metric_unit': metric_unit,
        'endpoint': endpoint,
        'user_id_hash': user_id_hash,
        'tags': tags or {}
    })


async def flush_batch_logs():
    """Flush all batched logs to database."""
    if _batch_logger.should_flush():
        await _batch_logger.flush()


# ============================================
# RESPONSE COMPRESSION
# ============================================

def should_compress_response(content_type: str, content_length: int) -> bool:
    """
    Determine if response should be compressed.
    
    Args:
        content_type: Response content type
        content_length: Response size in bytes
        
    Returns:
        True if response should be compressed
    """
    # Only compress text-based responses
    compressible_types = [
        'application/json',
        'text/html',
        'text/plain',
        'text/css',
        'application/javascript',
        'text/xml'
    ]
    
    # Only compress if > 1KB
    MIN_SIZE = 1024
    
    return (
        any(ct in content_type for ct in compressible_types) and
        content_length > MIN_SIZE
    )


# ============================================
# QUERY OPTIMIZATION HELPERS
# ============================================

def paginate_query(page: int = 1, page_size: int = 50, max_page_size: int = 100):
    """
    Calculate pagination parameters.
    
    Args:
        page: Page number (1-indexed)
        page_size: Items per page
        max_page_size: Maximum allowed page size
        
    Returns:
        Tuple of (offset, limit)
    """
    page = max(1, page)
    page_size = min(page_size, max_page_size)
    offset = (page - 1) * page_size
    return offset, page_size


# ============================================
# PERFORMANCE MONITORING
# ============================================

class PerformanceMonitor:
    """Monitor performance metrics."""
    
    def __init__(self):
        self._metrics: Dict[str, List[float]] = {}
    
    def record(self, metric_name: str, value: float):
        """Record a metric value."""
        if metric_name not in self._metrics:
            self._metrics[metric_name] = []
        self._metrics[metric_name].append(value)
        
        # Keep only last 1000 values
        if len(self._metrics[metric_name]) > 1000:
            self._metrics[metric_name] = self._metrics[metric_name][-1000:]
    
    def get_stats(self, metric_name: str) -> Dict[str, float]:
        """Get statistics for a metric."""
        values = self._metrics.get(metric_name, [])
        if not values:
            return {}
        
        sorted_values = sorted(values)
        return {
            'count': len(values),
            'avg': sum(values) / len(values),
            'min': min(values),
            'max': max(values),
            'p50': sorted_values[len(values) // 2],
            'p95': sorted_values[int(len(values) * 0.95)],
            'p99': sorted_values[int(len(values) * 0.99)]
        }
    
    def get_all_metrics(self) -> Dict[str, Dict[str, float]]:
        """Get all metrics."""
        return {name: self.get_stats(name) for name in self._metrics.keys()}


# Global performance monitor
_perf_monitor = PerformanceMonitor()


def record_performance_metric(metric_name: str, value: float):
    """Record a performance metric."""
    _perf_monitor.record(metric_name, value)


def get_performance_stats(metric_name: Optional[str] = None) -> Dict:
    """Get performance statistics."""
    if metric_name:
        return _perf_monitor.get_stats(metric_name)
    return _perf_monitor.get_all_metrics()

