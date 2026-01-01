"""
SDS平台日志模块
使用loguru配置日志系统
"""

import sys
from pathlib import Path
from loguru import logger
from src.core.config import get_settings


def setup_logging() -> logger:
    """
    配置日志系统

    Returns:
        配置好的logger实例
    """
    settings = get_settings()
    log_config = settings.logging

    # 清除默认处理器
    logger.remove()

    # 添加控制台输出
    logger.add(
        sys.stdout,
        level=log_config.level,
        format=log_config.format,
        colorize=True,
        diagnose=True,
        backtrace=True,
        enqueue=False
    )

    # 确保日志目录存在
    log_path = Path(log_config.path)
    log_dir = log_path.parent
    log_dir.mkdir(parents=True, exist_ok=True)

    # 添加文件输出
    logger.add(
        str(log_path),
        level=log_config.level,
        format=log_config.format,
        rotation=log_config.rotation,
        retention=log_config.retention,
        compression=log_config.compression,
        diagnose=True,
        backtrace=True,
        enqueue=True
    )

    # 配置logger实例
    logger.configure(
        handlers=[
            {
                "sink": sys.stdout,
                "level": log_config.level,
                "format": log_config.format,
                "colorize": True,
            },
            {
                "sink": str(log_path),
                "level": log_config.level,
                "format": log_config.format,
                "rotation": log_config.rotation,
                "retention": log_config.retention,
                "compression": log_config.compression,
            }
        ]
    )

    return logger


class LoggerMixin:
    """日志混入类，为类提供日志功能"""

    @property
    def log(self) -> logger:
        """获取logger实例"""
        return logger.bind(class_name=self.__class__.__name__)


def get_logger(name: str = None) -> logger:
    """
    获取指定名称的logger

    Args:
        name: logger名称（可选）

    Returns:
        logger实例
    """
    if name:
        return logger.bind(module=name)
    return logger

