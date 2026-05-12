from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from users.models import User
from .auth_serializers import UserSerializer, RegisterSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    """用户注册"""
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    """用户登录"""
    username = request.data.get('username')
    password = request.data.get('password')
    
    if not username or not password:
        return Response({
            'error': '请提供用户名和密码'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    user = authenticate(username=username, password=password)
    
    if user is not None:
        update_last_login(None, user)
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        })
    
    return Response({
        'error': '用户名或密码错误'
    }, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_info(request):
    """获取当前用户信息"""
    return Response(UserSerializer(request.user).data)


@api_view(['POST'])
@permission_classes([AllowAny])  # 允许未认证用户调用（前端已清除token）
def logout(request):
    """用户登出
    
    注意：由于未启用 token 黑名单功能，这里只是返回成功响应。
    实际的登出逻辑由前端清除 localStorage 中的 token 完成。
    如果需要服务端黑名单功能，需要：
    1. 在 INSTALLED_APPS 中添加 'rest_framework_simplejwt.token_blacklist'
    2. 运行 python manage.py migrate
    3. 在 SIMPLE_JWT 配置中设置 'BLACKLIST_AFTER_ROTATION': True
    """
    try:
        refresh_token = request.data.get('refresh')
        if refresh_token:
            # 尝试验证 token（可选）
            token = RefreshToken(refresh_token)
            # 如果启用了黑名单，可以调用 token.blacklist()
        return Response({'message': '登出成功'}, status=status.HTTP_200_OK)
    except Exception as e:
        # 即使 token 无效也返回成功，因为前端已经清除了 token
        return Response({'message': '登出成功'}, status=status.HTTP_200_OK)
