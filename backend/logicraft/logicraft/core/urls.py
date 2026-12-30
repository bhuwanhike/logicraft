from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    SignupView, LoginView, VehicleViewSet, DriverViewSet, WarehouseViewSet, ZoneViewSet, InventoryItemViewSet, StockMovementViewSet, TripViewSet, NotificationViewSet, AuditLogViewSet, ResourceCountView
)

router = DefaultRouter()
router.register(r'vehicles', VehicleViewSet, basename='vehicle')
router.register(r'drivers', DriverViewSet, basename='driver')
router.register(r'warehouses', WarehouseViewSet, basename='warehouse')
router.register(r'zones', ZoneViewSet, basename='zone')
router.register(r'inventory', InventoryItemViewSet, basename='inventory')
router.register(r'stock-movements', StockMovementViewSet, basename='stockmovement')
router.register(r'trips', TripViewSet, basename='trip')
router.register(r'notifications', NotificationViewSet, basename='notification')
router.register(r'audit-logs', AuditLogViewSet, basename='auditlog')

urlpatterns = [
    path('auth/signup', SignupView.as_view(), name='signup'),
    path('auth/login', LoginView.as_view(), name='login'),
    path('<str:resource>/count', ResourceCountView.as_view(), name='resource-count'),
    path('', include(router.urls)),
]
