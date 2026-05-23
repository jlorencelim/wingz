from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models
from django.db.models import FloatField
from django.db.models.expressions import RawSQL


class UserManager(UserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email=None, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    class UserRole(models.TextChoices):
        ADMIN = 'admin'
        RIDER = 'rider'
        DRIVER = 'driver'

    id_user = models.AutoField(primary_key=True)
    username = None
    role = models.CharField(max_length=50, choices=UserRole.choices)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=30)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'role']

    objects = UserManager()

    @property
    def is_admin(self):
        return self.role == self.UserRole.ADMIN

    def __str__(self):
        return self.email


class RideQuerySet(models.QuerySet):
    def annotate_distance(self, latitude, longitude):
        """Haversine distance (km) in SQL for efficient sorting on large tables."""
        sql = """
            6371.0 * acos(
                min(1.0, max(-1.0,
                    cos(radians(%s)) * cos(radians(pickup_latitude))
                    * cos(radians(pickup_longitude) - radians(%s))
                    + sin(radians(%s)) * sin(radians(pickup_latitude))
                ))
            )
        """
        params = [latitude, longitude, latitude]
        return self.annotate(
            distance_km=RawSQL(sql, params, output_field=FloatField()),
        )


class Ride(models.Model):
    class RideStatus(models.TextChoices):
        EN_ROUTE = 'en-route'
        PICKUP = 'pickup'
        DROP_OFF = 'drop-off'

    id_ride = models.AutoField(primary_key=True)
    status = models.CharField(max_length=30, choices=RideStatus.choices)
    rider = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='rides_as_rider',
        db_column='id_rider',
    )
    driver = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='rides_as_driver',
        db_column='id_driver',
    )
    pickup_latitude = models.FloatField()
    pickup_longitude = models.FloatField()
    dropoff_latitude = models.FloatField()
    dropoff_longitude = models.FloatField()
    pickup_time = models.DateTimeField()

    objects = RideQuerySet.as_manager()

    def __str__(self):
        return f'Ride {self.id_ride}'


class RideEvent(models.Model):
    id_ride_event = models.AutoField(primary_key=True)
    ride = models.ForeignKey(
        Ride,
        on_delete=models.CASCADE,
        related_name='ride_events',
        db_column='id_ride',
    )
    description = models.TextField()
    created_at = models.DateTimeField()

    def __str__(self):
        return f'Event {self.id_ride_event} for ride {self.ride_id}'
