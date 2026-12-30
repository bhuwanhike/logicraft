from rest_framework import generics, permissions, status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth.hashers import check_password, make_password
from django.db import transaction
from .models import *
from .serializers import *
from django.shortcuts import get_object_or_404
from django.db.models import Count

# --- Auth Views ---
class SignupView(APIView):
    permission_classes = [permissions.AllowAny]

    @transaction.atomic
    def post(self, request):
        data = request.data
        email = data.get('email', '').strip().lower()
        if User.objects.filter(email=email).exists():
            return Response({'error': 'An account with that email already exists.', 'code': 'duplicate-email'}, status=status.HTTP_409_CONFLICT)
        username = email.split('@')[0]
        while User.objects.filter(username=username).exists():
            username += '1'
        password_hash = make_password(data['password'])
        user = User.objects.create(
            username=username,
            email=email,
            password_hash=password_hash,
            first_name=data.get('name', '').split(' ')[0],
            last_name=' '.join(data.get('name', '').split(' ')[1:]),
            name=data.get('name', ''),
            company=data.get('company', ''),
            status='active',
            is_active=True,
        )
        role_label = data.get('role', '')
        role = Role.objects.filter(display_name=role_label).first() or Role.objects.filter(name='ROLE_VIEWER').first()
        if role:
            UserRole.objects.create(user=user, role=role)
        refresh = RefreshToken.for_user(user)
        return Response({
            'token': str(refresh.access_token),
            'tokenType': 'Bearer',
            'id': str(user.id),
            'username': user.username,
            'email': user.email,
            'name': user.name,
            'company': user.company,
            'role': role.display_name if role else 'Viewer',
        }, status=status.HTTP_201_CREATED)

class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        data = request.data
        email = data.get('email', '').strip().lower()
        password = data.get('password', '')
        user = User.objects.filter(email=email).first()
        if not user or not check_password(password, user.password_hash):
            return Response({'error': 'That email and password combination does not match an account.', 'code': 'invalid-credentials'}, status=status.HTTP_401_UNAUTHORIZED)
        refresh = RefreshToken.for_user(user)
        role = UserRole.objects.filter(user=user).select_related('role').first()
        role_label = role.role.display_name if role else 'Team member'
        return Response({
            'token': str(refresh.access_token),
            'tokenType': 'Bearer',
            'id': str(user.id),
            'username': user.username,
            'email': user.email,
            'name': user.name,
            'company': user.company,
            'role': role_label,
        })

# --- Resource ViewSets ---
class VehicleViewSet(viewsets.ModelViewSet):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer

class DriverViewSet(viewsets.ModelViewSet):
    queryset = Driver.objects.all()
    serializer_class = DriverSerializer

class WarehouseViewSet(viewsets.ModelViewSet):
    queryset = Warehouse.objects.all()
    serializer_class = WarehouseSerializer

class ZoneViewSet(viewsets.ModelViewSet):
    queryset = Zone.objects.all()
    serializer_class = ZoneSerializer

class InventoryItemViewSet(viewsets.ModelViewSet):
    queryset = InventoryItem.objects.all()
    serializer_class = InventoryItemSerializer

class StockMovementViewSet(viewsets.ModelViewSet):
    queryset = StockMovement.objects.all()
    serializer_class = StockMovementSerializer

class TripViewSet(viewsets.ModelViewSet):
    queryset = Trip.objects.all()
    serializer_class = TripSerializer

class NotificationViewSet(viewsets.ModelViewSet):
    queryset = Notification.objects.all()
    serializer_class = NotificationSerializer

class AuditLogViewSet(viewsets.ModelViewSet):
    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer

# --- Count endpoints ---
class ResourceCountView(APIView):
    def get(self, request, resource):
        model_map = {
            'vehicles': Vehicle,
            'drivers': Driver,
            'warehouses': Warehouse,
            'zones': Zone,
            'inventory': InventoryItem,
            'trips': Trip,
            'notifications': Notification,
            'audit-logs': AuditLog,
            'users': User,
        }
        model = model_map.get(resource)
        if not model:
            return Response({'error': f'Unknown resource: {resource}'}, status=404)
        count = model.objects.count()
        return Response({'count': count})
