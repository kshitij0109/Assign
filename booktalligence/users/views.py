"""
Views for the users app - User authentication and management
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User
from .serializers import (
    UserSerializer, UserRegisterSerializer,
    CustomTokenObtainPairSerializer, UserDetailSerializer
)


class AuthViewSet(viewsets.ViewSet):
    """
    ViewSet for user authentication
    
    /auth/register/ - POST to register new user
    /auth/login/ - POST to get JWT tokens
    /auth/me/ - GET current user profile
    /auth/logout/ - POST to logout (clear tokens)
    """
    permission_classes = [permissions.AllowAny]
    
    @action(detail=False, methods=['post'])
    def register(self, request):
        """
        POST /api/auth/register/
        Request: {"username": "...", "email": "...", "password": "...", "password_confirm": "..."}
        Response: {"user": {...}, "tokens": {"access": "...", "refresh": "..."}}
        """
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate tokens
            refresh = RefreshToken.for_user(user)
            
            return Response({
                'user': UserSerializer(user).data,
                'tokens': {
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                }
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=False, methods=['post'])
    def login(self, request):
        """
        POST /api/auth/login/
        Request: {"username": "...", "password": "..."}
        Response: {"tokens": {"access": "...", "refresh": "..."}, "user": {...}}
        """
        username = request.data.get('username')
        password = request.data.get('password')
        
        try:
            user = User.objects.get(username=username)
            if user.check_password(password):
                refresh = RefreshToken.for_user(user)
                return Response({
                    'tokens': {
                        'access': str(refresh.access_token),
                        'refresh': str(refresh),
                    },
                    'user': UserSerializer(user).data
                })
            else:
                return Response(
                    {'error': 'Invalid credentials'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'},
                status=status.HTTP_401_UNAUTHORIZED
            )
    
    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        """
        GET /api/auth/me/ - Get current user profile (requires auth)
        """
        serializer = UserDetailSerializer(request.user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def logout(self, request):
        """
        POST /api/auth/logout/ - Logout current user
        Note: With JWT, logout is handled client-side by deleting token
        """
        return Response(
            {'message': 'Logout successful. Delete token from client.'},
            status=status.HTTP_200_OK
        )
