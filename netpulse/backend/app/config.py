"""
Application configuration loaded from environment variables (.env).
Centralizes every tunable value used across the NetPulse platform.
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "NetPulse"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database
    DATABASE_URL: str = "postgresql://netpulse_user:netpulse_pass@localhost:5432/netpulse_db"

    # JWT
    SECRET_KEY: str = "insecure-dev-secret-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # CORS
    CORS_ORIGINS: str = "http://localhost:5500,http://127.0.0.1:5500"

    # Packet capture
    CAPTURE_INTERFACE: str = "eth0"
    CAPTURE_ENABLED: bool = True
    CAPTURE_FILTER: str = "ip or arp"

    # Alert thresholds
    ALERT_BANDWIDTH_BPS: int = 5_000_000
    ALERT_PPS_THRESHOLD: int = 500
    ALERT_DNS_REQUESTS_PER_MIN: int = 200
    ALERT_LARGE_PACKET_BYTES: int = 1500
    ALERT_ICMP_PER_MIN: int = 100
    ALERT_CONNECTIONS_PER_IP: int = 50

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/netpulse.log"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]


@lru_cache()
def get_settings() -> Settings:
    """Return a cached Settings instance (singleton)."""
    return Settings()


settings = get_settings()
