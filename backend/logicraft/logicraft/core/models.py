from django.db import models

class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    display_name = models.CharField(max_length=100)
    rank = models.IntegerField()

    class Meta:
        db_table = 'roles'

class User(models.Model):
    username = models.CharField(max_length=50, unique=True)
    email = models.EmailField(unique=True)
    password_hash = models.CharField(max_length=128)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50, blank=True)
    name = models.CharField(max_length=100)
    company = models.CharField(max_length=100)
    status = models.CharField(max_length=20)
    is_active = models.BooleanField(default=True)
    workspace_id = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_active_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'users'

class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.ForeignKey(Role, on_delete=models.CASCADE)

    class Meta:
        db_table = 'user_roles'
        unique_together = ('user', 'role')

class Vehicle(models.Model):
    plate = models.CharField(max_length=20)
    type = models.CharField(max_length=50)
    status = models.CharField(max_length=20)
    vin = models.CharField(max_length=50)
    make = models.CharField(max_length=50)
    model = models.CharField(max_length=50)
    year = models.IntegerField()
    capacity_kg = models.FloatField()
    fuel_level = models.FloatField()
    odometer_km = models.FloatField()
    last_service_at = models.DateTimeField(null=True, blank=True)
    next_service_at = models.DateTimeField(null=True, blank=True)
    location_label = models.CharField(max_length=100)
    lat = models.FloatField()
    lng = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    current_driver = models.ForeignKey('Driver', null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        db_table = 'vehicles'

class Driver(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    status = models.CharField(max_length=20)
    license_number = models.CharField(max_length=50)
    license_expiry = models.DateField()
    safety_score = models.FloatField()
    rating = models.FloatField()
    trips_completed = models.IntegerField()
    weekly_hours = models.FloatField()
    certifications = models.TextField()
    joined_at = models.DateTimeField()

    class Meta:
        db_table = 'drivers'

class Warehouse(models.Model):
    name = models.CharField(max_length=100)
    status = models.CharField(max_length=20)
    address = models.CharField(max_length=200)
    lat = models.FloatField()
    lng = models.FloatField()
    used_capacity = models.FloatField()
    total_capacity = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'warehouses'

class Zone(models.Model):
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=100)
    description = models.TextField()
    status = models.CharField(max_length=20)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    capacity_units = models.IntegerField()
    used_capacity = models.IntegerField()
    dock_doors = models.IntegerField()
    temperature_controlled = models.BooleanField()

    class Meta:
        db_table = 'zones'

class InventoryItem(models.Model):
    sku = models.CharField(max_length=50)
    name = models.CharField(max_length=100)
    unit = models.CharField(max_length=20)
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)
    quantity = models.IntegerField()
    reserved_quantity = models.IntegerField()
    reorder_point = models.IntegerField()
    reorder_quantity = models.IntegerField()
    bin_location = models.CharField(max_length=50)
    weight_kg = models.FloatField()
    last_movement_at = models.DateTimeField(null=True, blank=True)
    zone = models.ForeignKey(Zone, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        db_table = 'inventory_items'

class StockMovement(models.Model):
    kind = models.CharField(max_length=20)
    delta = models.IntegerField()
    balance_after = models.IntegerField()
    description = models.TextField()
    reference = models.CharField(max_length=100)
    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE)
    occurred_at = models.DateTimeField()
    warehouse = models.ForeignKey(Warehouse, on_delete=models.CASCADE)

    class Meta:
        db_table = 'stock_movements'

class Trip(models.Model):
    reference = models.CharField(max_length=50)
    plate = models.CharField(max_length=20)
    status = models.CharField(max_length=20)
    origin = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    lat = models.FloatField()
    lng = models.FloatField()
    eta = models.DateTimeField()
    speed_kph = models.FloatField()
    fuel_level = models.FloatField()
    heading_deg = models.FloatField()
    distance_km = models.FloatField()
    last_reported_at = models.DateTimeField()
    driver = models.ForeignKey(Driver, null=True, blank=True, on_delete=models.SET_NULL)
    vehicle = models.ForeignKey(Vehicle, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        db_table = 'trips'

class Notification(models.Model):
    level = models.CharField(max_length=20)
    title = models.CharField(max_length=100)
    body = models.TextField()
    entity_type = models.CharField(max_length=50)
    entity_id = models.IntegerField()
    reference = models.CharField(max_length=100)
    is_read = models.BooleanField(default=False)
    read_at = models.DateTimeField(null=True, blank=True)
    raised_at = models.DateTimeField()

    class Meta:
        db_table = 'notifications'

class AuditLog(models.Model):
    at = models.DateTimeField()
    actor_name = models.CharField(max_length=100)
    actor_role = models.CharField(max_length=50)
    action = models.CharField(max_length=100)
    entity_type = models.CharField(max_length=50)
    entity_id = models.IntegerField()
    summary = models.TextField()
    ip = models.CharField(max_length=50)
    user_agent = models.CharField(max_length=200, default='Recorded by service')

    class Meta:
        db_table = 'audit_logs'
