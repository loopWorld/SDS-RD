"""
SDS平台后端主应用入口
FastAPI应用初始化和配置
"""

import sys
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import loguru

from src.core.config import get_settings
from src.core.logging import setup_logging
from src.common.exceptions import SDSException
from src.interfaces.middleware.auth import (
    AuthenticationMiddleware,
    PortAccessMiddleware,
    RequestLoggingMiddleware,
    ExceptionHandlingMiddleware
)


# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

# 初始化日志
logger = setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    启动时初始化，关闭时清理
    """
    # 启动时
    settings = get_settings()
    logger.info(f"🚀 启动SDS平台后端服务 v{settings.app.version}")
    logger.info(f"📍 运行地址: http://{settings.app.host}:{settings.app.port}")
    logger.info(f"🗂️  调试模式: {'开启' if settings.app.debug else '关闭'}")

    # 初始化数据库连接
    from src.infrastructure.database.mongo_client import get_mongo_client
    try:
        mongo_client = get_mongo_client()
        # 测试连接
        is_connected = await mongo_client.ping()
        if is_connected:
            logger.info("✅ MongoDB连接成功")
        else:
            logger.error("❌ MongoDB连接失败")
    except Exception as e:
        logger.error(f"❌ MongoDB连接失败: {e}")
        raise

    # 初始化索引
    from src.infrastructure.database.migrations.init_indexes import init_indexes
    try:
        await init_indexes()
        logger.info("✅ 数据库索引初始化完成")
    except Exception as e:
        logger.warning(f"⚠️  数据库索引初始化失败: {e}")

    yield

    # 关闭时
    logger.info("👋 正在关闭SDS平台后端服务...")


def create_app() -> FastAPI:
    """
    创建FastAPI应用实例

    Returns:
        配置好的FastAPI应用
    """
    settings = get_settings()

    app = FastAPI(
        title="SDS Platform Backend API",
        description="""
        ## SDS平台多端口后端API

        支持四个独立端口：
        - **用户端 (User Portal)**: 店铺管理、订单提交、记账功能
        - **工厂端 (Factory Portal)**: 订单接收、生产管理、多工厂关联
        - **管理端 (Admin Portal)**: 模板管理、产品管理、系统监控
        - **开发端 (Dev Portal)**: 账号分析、异常处理、系统调试

        ### 核心特性
        - 子账号端口隔离
        - JWT Token认证
        - 微信登录集成
        - 异步MongoDB支持
        """,
        version=settings.app.version,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan
    )

    # 添加中间件（顺序很重要：先添加的后执行）
    app.add_middleware(ExceptionHandlingMiddleware)
    app.add_middleware(RequestLoggingMiddleware)
    app.add_middleware(PortAccessMiddleware)
    app.add_middleware(AuthenticationMiddleware)

    # 配置CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors.allow_origins,
        allow_credentials=settings.cors.allow_credentials,
        allow_methods=settings.cors.allow_methods,
        allow_headers=settings.cors.allow_headers,
        max_age=settings.cors.max_age,
    )

    # 注册异常处理器
    @app.exception_handler(SDSException)
    async def sds_exception_handler(request: Request, exc: SDSException):
        """处理业务异常"""
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": exc.code,
                "message": exc.message,
                "details": exc.details
            }
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """处理通用异常"""
        logger.exception(f"未处理的异常: {exc}")
        return JSONResponse(
            status_code=500,
            content={
                "code": 5000,
                "message": "服务器内部错误",
                "details": str(exc) if settings.app.debug else None
            }
        )

    # 注册路由
    register_routes(app)

    return app


def register_routes(app: FastAPI) -> None:
    """注册所有API路由"""

    # 导入各端口的路由模块
    from src.interfaces.api.v1.auth import router as auth_router
    from src.interfaces.api.v1.users import router as user_router
    from src.interfaces.api.v1.factories import router as factory_router
    from src.interfaces.api.v1.admin import router as admin_router
    from src.interfaces.api.v1.dev import router as dev_router

    # 注册认证路由（无端口前缀，通用）
    app.include_router(auth_router, prefix="/api/v1")

    # 注册各端口路由
    app.include_router(user_router, prefix="/api/v1/user", tags=["用户端"])
    app.include_router(factory_router, prefix="/api/v1/factory", tags=["工厂端"])
    app.include_router(admin_router, prefix="/api/v1/admin", tags=["管理端"])
    app.include_router(dev_router, prefix="/api/v1/dev", tags=["开发端"])

    # 健康检查接口
    @app.get("/health", tags=["系统"])
    async def health_check():
        """健康检查接口"""
        return {
            "status": "healthy",
            "service": "SDS Platform Backend",
            "version": get_settings().app.version
        }

    @app.get("/", tags=["系统"])
    async def root():
        """根路径"""
        return {
            "service": "SDS Platform Backend",
            "version": get_settings().app.version,
            "docs": "/docs",
            "health": "/health"
        }


# 创建应用实例
app = create_app()


if __name__ == "__main__":
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "src.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=settings.app.debug,
        log_level="info"
    )
