from redis.asyncio import Redis
from redis import Redis as syncRedis

redis_client = Redis(
    host='redis',
    port=6379,
    decode_responses=True
)

async def get_redis() -> Redis:
    return redis_client
