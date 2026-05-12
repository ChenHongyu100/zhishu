"""
工具函数模块
"""
import logging
from functools import wraps
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger('document_processor')


def handle_exceptions(func):
    """
    装饰器：统一处理视图函数的异常
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            logger.warning(f"参数错误: {str(e)}")
            return Response(
                {'error': f'参数错误: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            logger.error(f"权限错误: {str(e)}")
            return Response(
                {'error': '文件访问权限错误'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            logger.error(f"未预期的错误: {str(e)}", exc_info=True)
            return Response(
                {'error': f'服务器错误: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    return wrapper


def validate_file_size(file, max_size_mb=10):
    """
    验证文件大小
    
    Args:
        file: 上传的文件对象
        max_size_mb: 最大文件大小(MB)
    
    Returns:
        tuple: (is_valid, error_message)
    """
    max_size = max_size_mb * 1024 * 1024
    if file.size > max_size:
        return False, f'文件大小不能超过{max_size_mb}MB'
    return True, None


def validate_file_type(file, allowed_extensions):
    """
    验证文件类型
    
    Args:
        file: 上传的文件对象
        allowed_extensions: 允许的文件扩展名列表
    
    Returns:
        tuple: (is_valid, error_message)
    """
    file_ext = file.name.split('.')[-1].lower()
    if file_ext not in allowed_extensions:
        return False, f'仅支持{", ".join(allowed_extensions)}格式的文件'
    return True, None
