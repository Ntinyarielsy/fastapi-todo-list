from slowapi import Limiter
from .deps import rate_limit_key

limiter = Limiter(key_func=rate_limit_key)