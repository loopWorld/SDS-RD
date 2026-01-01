"""
SDS平台业务异常定义
"""


class SDSException(Exception):
    """SDS平台基础异常类"""

    def __init__(
        self,
        message: str,
        code: str = "ERROR",
        status_code: int = 400,
        details: dict = None
    ):
        self.message = message
        self.code = code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class AuthenticationError(SDSException):
    """认证异常"""

    def __init__(self, message: str = "认证失败", details: dict = None):
        super().__init__(
            message=message,
            code="AUTH_ERROR",
            status_code=401,
            details=details
        )


class InvalidTokenError(AuthenticationError):
    """无效Token异常"""

    def __init__(self, message: str = "无效的Token"):
        super().__init__(message=message)


class TokenExpiredError(AuthenticationError):
    """Token过期异常"""

    def __init__(self, message: str = "Token已过期"):
        super().__init__(message=message)


class PortAccessDeniedError(AuthenticationError):
    """端口访问被拒绝异常"""

    def __init__(self, port_type: str, message: str = None):
        msg = message or f"无法访问{port_type}端口"
        details = {"port_type": port_type}
        super().__init__(message=msg, details=details)


class SubaccountIsolationError(AuthenticationError):
    """子账号端口隔离异常"""

    def __init__(self, user_port: str, requested_port: str):
        message = f"该子账号属于{user_port}端口，无法登录{requested_port}端口"
        details = {
            "user_port": user_port,
            "requested_port": requested_port
        }
        super().__init__(message=message, details=details)


class AuthorizationError(SDSException):
    """授权异常"""

    def __init__(self, message: str = "权限不足", details: dict = None):
        super().__init__(
            message=message,
            code="PERMISSION_ERROR",
            status_code=403,
            details=details
        )


class NotFoundError(SDSException):
    """资源不存在异常"""

    def __init__(self, resource_type: str, resource_id: str = None):
        message = f"{resource_type}不存在"
        if resource_id:
            message += f": {resource_id}"
        details = {"resource_type": resource_type}
        if resource_id:
            details["resource_id"] = resource_id
        super().__init__(
            message=message,
            code="NOT_FOUND",
            status_code=404,
            details=details
        )


class ValidationError(SDSException):
    """数据验证异常"""

    def __init__(self, message: str = "数据验证失败", details: dict = None):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            status_code=422,
            details=details
        )


class ConflictError(SDSException):
    """资源冲突异常"""

    def __init__(self, message: str = "资源冲突", details: dict = None):
        super().__init__(
            message=message,
            code="CONFLICT",
            status_code=409,
            details=details
        )


class DuplicateError(ConflictError):
    """重复资源异常"""

    def __init__(self, resource_type: str, field: str, value: str):
        message = f"{resource_type}已存在: {field}={value}"
        details = {
            "resource_type": resource_type,
            "field": field,
            "value": value
        }
        super().__init__(message=message, details=details)


class RateLimitError(SDSException):
    """请求频率限制异常"""

    def __init__(self, message: str = "请求过于频繁", retry_after: int = 60):
        super().__init__(
            message=message,
            code="RATE_LIMIT",
            status_code=429,
            details={"retry_after": retry_after}
        )


class BusinessError(SDSException):
    """业务异常"""

    def __init__(self, message: str, details: dict = None):
        super().__init__(
            message=message,
            code="BUSINESS_ERROR",
            status_code=400,
            details=details
        )


class ServerError(SDSException):
    """服务器内部异常"""

    def __init__(self, message: str = "服务器内部错误", details: dict = None):
        super().__init__(
            message=message,
            code="SERVER_ERROR",
            status_code=500,
            details=details
        )


class DatabaseError(ServerError):
    """数据库异常"""

    def __init__(self, message: str = "数据库操作失败", details: dict = None):
        super().__init__(message=message, details=details)


class SubaccountCreationError(BusinessError):
    """子账号创建异常"""

    def __init__(self, message: str):
        super().__init__(message=message)


class SubaccountLimitExceededError(BusinessError):
    """子账号数量超限异常"""

    def __init__(self, port_type: str, limit: int):
        message = f"{port_type}端口子账号数量已达上限({limit}个)"
        details = {"port_type": port_type, "limit": limit}
        super().__init__(message=message, details=details)

