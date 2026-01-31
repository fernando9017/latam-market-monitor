"""
Rate Limiter and Caching Utilities
Handles API rate limits gracefully
"""
import time
import json
import os
from datetime import datetime, timedelta
from functools import wraps
import logging

logger = logging.getLogger(__name__)

# Cache directory
CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'cache')
os.makedirs(CACHE_DIR, exist_ok=True)

class RateLimiter:
    """Simple rate limiter with exponential backoff"""
    
    def __init__(self, calls_per_minute: int = 10, backoff_factor: float = 2.0):
        self.calls_per_minute = calls_per_minute
        self.backoff_factor = backoff_factor
        self.last_call_time = 0
        self.min_interval = 60.0 / calls_per_minute
        self.current_backoff = 0
        
    def wait(self):
        """Wait appropriate time before next API call"""
        now = time.time()
        elapsed = now - self.last_call_time
        
        wait_time = max(0, self.min_interval - elapsed + self.current_backoff)
        
        if wait_time > 0:
            logger.debug(f"Rate limiter: waiting {wait_time:.2f}s")
            time.sleep(wait_time)
        
        self.last_call_time = time.time()
    
    def on_success(self):
        """Reset backoff on successful call"""
        self.current_backoff = 0
    
    def on_rate_limit(self):
        """Increase backoff on rate limit error"""
        if self.current_backoff == 0:
            self.current_backoff = 1
        else:
            self.current_backoff = min(self.current_backoff * self.backoff_factor, 60)
        logger.warning(f"Rate limited. Backoff increased to {self.current_backoff}s")


class DataCache:
    """Simple file-based cache for API responses"""
    
    def __init__(self, cache_duration_minutes: int = 5):
        self.cache_duration = timedelta(minutes=cache_duration_minutes)
        self.cache_file = os.path.join(CACHE_DIR, 'market_data_cache.json')
        self._load_cache()
    
    def _load_cache(self):
        """Load cache from file"""
        try:
            if os.path.exists(self.cache_file):
                with open(self.cache_file, 'r') as f:
                    self.cache = json.load(f)
            else:
                self.cache = {}
        except Exception as e:
            logger.error(f"Error loading cache: {e}")
            self.cache = {}
    
    def _save_cache(self):
        """Save cache to file"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.cache, f)
        except Exception as e:
            logger.error(f"Error saving cache: {e}")
    
    def get(self, key: str):
        """Get cached value if not expired"""
        if key in self.cache:
            entry = self.cache[key]
            cached_time = datetime.fromisoformat(entry['timestamp'])
            
            if datetime.now() - cached_time < self.cache_duration:
                logger.debug(f"Cache hit for {key}")
                return entry['data']
            else:
                logger.debug(f"Cache expired for {key}")
        
        return None
    
    def set(self, key: str, data):
        """Store value in cache"""
        self.cache[key] = {
            'timestamp': datetime.now().isoformat(),
            'data': data
        }
        self._save_cache()
        logger.debug(f"Cached {key}")
    
    def clear(self):
        """Clear all cache"""
        self.cache = {}
        self._save_cache()


def with_retry(max_retries: int = 3, delay: float = 2.0):
    """Decorator for retrying failed API calls"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if "429" in str(e) or "Too Many Requests" in str(e):
                        wait_time = delay * (2 ** attempt)
                        logger.warning(f"Rate limited on {func.__name__}, retry {attempt + 1}/{max_retries} in {wait_time}s")
                        time.sleep(wait_time)
                    else:
                        logger.error(f"Error in {func.__name__}: {e}")
                        if attempt < max_retries - 1:
                            time.sleep(delay)
            
            logger.error(f"All retries failed for {func.__name__}")
            raise last_exception
        
        return wrapper
    return decorator


# Global instances
rate_limiter = RateLimiter(calls_per_minute=6)  # Conservative limit
data_cache = DataCache(cache_duration_minutes=5)
