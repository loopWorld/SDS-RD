"""
SDS平台后端配置模块
使用pydantic-settings进行环境变量配置管理
"""

from typing import Dict, List, Optional, Union
from pathlib import Path
from functools import lru_cache

from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppConfig(BaseModel):
    """应用配置"""
    name: str = "SDS Platform Backend"
    version: str = "1.0.0"
    debug: bool = True
    host: str = "0.0.0.0"
    port: int = 8000


class MongoDBConfig(BaseModel):
    """MongoDB配置"""
    host: str = "localhost"
    port: int = 27017
    username: str = "admin"
    password: str = "password123"
    database: str = "sds_platform"
    auth_source: str = "admin"
    min_pool_size: int = 5
    max_pool_size: int = 100
    max_idle_time_ms: int = 60000
    connect_timeout_ms: int = 5000
    server_selection_timeout_ms: int = 5000

    @property
    def connection_url(self) -> str:
        """生成MongoDB连接URL"""
        return (
            f"mongodb://{self.username}:{self.password}@"
            f"{self.host}:{self.port}/{self.database}"
            f"?authSource={self.auth_source}"
        )


class JWTConfig(BaseModel):
    """JWT认证配置"""
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24  # 24小时
    refresh_token_expire_days: int = 7

    port_token_expiry: Dict[str, int] = Field(default_factory=lambda: {
        "user": 24,
        "factory": 24,
        "admin": 12,
        "dev": 8
    })


class PortInfo(BaseModel):
    """端口信息配置"""
    name: str
    code: str
    description: str
    required_permission: Optional[str] = None
    features: List[str] = Field(default_factory=list)
    subaccount_allowed: bool = True
    max_subaccounts: int = 10


class PortsConfig(BaseModel):
    """多端口配置"""
    user: PortInfo
    factory: PortInfo
    admin: PortInfo
    dev: PortInfo


class WeChatConfig(BaseModel):
    """微信登录配置"""
    app_id: str = "your-wechat-app-id"
    app_secret: str = "your-wechat-app-secret"
    redirect_uri: str = "http://localhost:3000/auth/callback"
    callback_urls: Dict[str, str] = Field(default_factory=dict)


class PasswordConfig(BaseModel):
    """密码策略配置"""
    min_length: int = 8
    require_uppercase: bool = True
    require_lowercase: bool = True
    require_digit: bool = True
    require_special_char: bool = False
    max_age_days: int = 90
    prevent_reuse: int = 5


class SubaccountConfig(BaseModel):
    """子账号配置"""
    limits: Dict[str, int] = Field(default_factory=lambda: {
        "user": 10,
        "factory": 20,
        "admin": 5,
        "dev": 3
    })
    default_permissions: List[str] = Field(default_factory=list)


class LoggingConfig(BaseModel):
    """日志配置"""
    level: str = "INFO"
    format: str = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>"
    rotation: str = "10 MB"
    retention: str = "1 week"
    compression: str = "gz"
    path: str = "logs/sds_platform.log"


class CORSConfig(BaseModel):
    """CORS配置"""
    allow_origins: List[str] = Field(default_factory=lambda: [
        "http://localhost:3000",
        "http://localhost:8080"
    ])
    allow_methods: List[str] = Field(default_factory=lambda: ["*"])
    allow_headers: List[str] = Field(default_factory=lambda: ["*"])
    allow_credentials: bool = True
    max_age: int = 86400


class RateLimitPortConfig(BaseModel):
    """端口速率限制配置"""
    per_minute: int = 60
    per_hour: int = 1000


class RateLimitConfig(BaseModel):
    """速率限制配置"""
    enabled: bool = True
    default_requests_per_minute: int = 60
    default_requests_per_hour: int = 1000
    port_limits: Dict[str, RateLimitPortConfig] = Field(default_factory=dict)


class AuditLogConfig(BaseModel):
    """审计日志配置"""
    enabled: bool = True
    collections: List[str] = Field(default_factory=lambda: [
        "users", "orders", "factories", "subaccounts"
    ])
    retention_days: int = 90


class Settings(BaseSettings):
    """
    应用配置类
    读取环境变量和config.yaml文件
    """
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

    # 配置部分
    app: AppConfig = Field(default_factory=AppConfig)
    mongodb: MongoDBConfig = Field(default_factory=MongoDBConfig)
    jwt: JWTConfig = Field(default_factory=JWTConfig)
    ports: PortsConfig = Field(default_factory=PortsConfig)
    wechat: WeChatConfig = Field(default_factory=WeChatConfig)
    password: PasswordConfig = Field(default_factory=PasswordConfig)
    subaccount: SubaccountConfig = Field(default_factory=SubaccountConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)
    cors: CORSConfig = Field(default_factory=CORSConfig)
    rate_limit: RateLimitConfig = Field(default_factory=RateLimitConfig)
    audit_log: AuditLogConfig = Field(default_factory=AuditLogConfig)

    @classmethod
    def from_yaml(cls, config_path: Union[str, Path] = "config.yaml") -> "Settings":
        """从YAML文件加载配置"""
        import yaml

        if isinstance(config_path, str):
            config_path = Path(config_path)

        if not config_path.exists():
            return cls()

        with open(config_path, "r", encoding="utf-8") as f:
            config_data = yaml.safe_load(f)

        if not config_data:
            return cls()

        # 解析配置数据
        parsed_config = {}
        for key, value in config_data.items():
            if key == "app":
                parsed_config["app"] = AppConfig(**value)
            elif key == "mongodb":
                parsed_config["mongodb"] = MongoDBConfig(**value)
            elif key == "jwt":
                parsed_config["jwt"] = JWTConfig(**value)
            elif key == "ports":
                parsed_config["ports"] = PortsConfig(
                    user=PortInfo(**value.get("user", {})),
                    factory=PortInfo(**value.get("factory", {})),
                    admin=PortInfo(**value.get("admin", {})),
                    dev=PortInfo(**value.get("dev", {}))
                )
            elif key == "wechat":
                parsed_config["wechat"] = WeChatConfig(**value)
            elif key == "password":
                parsed_config["password"] = PasswordConfig(**value)
            elif key == "subaccount":
                parsed_config["subaccount"] = SubaccountConfig(**value)
            elif key == "logging":
                parsed_config["logging"] = LoggingConfig(**value)
            elif key == "cors":
                parsed_config["cors"] = CORSConfig(**value)
            elif key == "rate_limit":
                rate_config = value.get("port_limits", {})
                parsed_config["rate_limit"] = RateLimitConfig(
                    enabled=value.get("enabled", True),
                    default_requests_per_minute=value.get("default_requests_per_minute", 60),
                    default_requests_per_hour=value.get("default_requests_per_hour", 1000),
                    port_limits={
                        k: RateLimitPortConfig(**v) for k, v in rate_config.items()
                    }
                )
            elif key == "audit_log":
                parsed_config["audit_log"] = AuditLogConfig(**value)

        return cls(**parsed_config)


@lru_cache()
def get_settings() -> Settings:
    """获取应用配置（单例模式）"""
    return Settings.from_yaml("config.yaml")

