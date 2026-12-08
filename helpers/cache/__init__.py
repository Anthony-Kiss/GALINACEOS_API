import os
import redis
from helpers.logger import logger

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    decode_responses=True,
)


def get_redis():
    try:
        redis_client.ping()
        return redis_client
    except redis.RedisError as exc:
        logger.warning(f"Redis indisponível ({exc}); seguindo sem cache.")
        return None


def invalidate_pattern(pattern: str) -> None:
    cache = get_redis()
    if not cache:
        return
    try:
        keys = list(cache.scan_iter(match=pattern))
        if keys:
            cache.delete(*keys)
            logger.info(f"Cache invalidado ({len(keys)} chave(s)) para padrão: {pattern}")
    except redis.RedisError as exc:
        logger.warning(f"Falha ao invalidar cache ({pattern}): {exc}")