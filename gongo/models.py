
from django.db import models
from django.contrib.auth.models import User
from datetime import timedelta


# Destination Model
class Destination(models.Model):
    destination_name = models.CharField(max_length=100, unique=True)
    state_region = models.CharField(max_length=100)
    country = models.CharField(
        max_length=100,
        default='India',
        db_default='India'
    )
    description = models.TextField(blank=True)

    def __str__(self):
        return self.destination_name


# Accommodation Model
class Accommodation(models.Model):
    accommodation_name = models.CharField(max_length=150)
    destination = models.ForeignKey(
        Destination,
        on_delete=models.CASCADE,
        related_name='accommodations'
    )
    accommodation_type = models.CharField(max_length=50)
    price_per_night = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True
    )

    description = models.TextField(blank=True)

    is_available = models.BooleanField(
        default=True,
        db_default=True
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['destination', 'accommodation_name'],
                name='unique_accommodation_per_destination'
            )
        ]

    def __str__(self):
        return self.accommodation_name


# Activity Model
class Activity(models.Model):
    destination = models.ForeignKey(
        Destination,
        on_delete=models.CASCADE,
        related_name='activities'
    )
    activity_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    estimated_cost = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        db_default=0
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['destination', 'activity_name'],
                name='unique_activity_per_destination'
            )
        ]

    def __str__(self):
        return self.activity_name


# Trip Model
class Trip(models.Model):

    TRIP_STATUS = [
        ('Planned', 'Planned'),
        ('Ongoing', 'Ongoing'),
        ('Completed', 'Completed'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    destination_record = models.ForeignKey(
        Destination,
        on_delete=models.PROTECT,
        related_name='trips'
    )

    accommodation = models.ForeignKey(
        Accommodation,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='trips'
    )

    traveller = models.CharField(max_length=100)
    email = models.EmailField()
    mobile = models.CharField(max_length=10)
    travel_date = models.DateField()

    duration_days = models.PositiveIntegerField(
        default=1,
        db_default=1
    )

    status = models.CharField(
        max_length=20,
        choices=TRIP_STATUS,
        default='Planned',
        db_default='Planned'
    )

    budget = models.IntegerField()
    trip_type = models.CharField(max_length=20)
    adults_count = models.IntegerField()
    children_count = models.IntegerField()

    selected_activities = models.ManyToManyField(
        Activity,
        through='TripActivity',
        related_name='trips',
        blank=True
    )

    comments = models.TextField(blank=True)

    @property
    def expected_end_date(self):
        return self.travel_date + timedelta(days=self.duration_days - 1)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration_days__gte=1),
                name='trip_duration_at_least_one_day'
            )
        ]

    def __str__(self):
        return self.destination_record.destination_name


# TripActivity Model
class TripActivity(models.Model):
    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        related_name='trip_activities'
    )
    activity = models.ForeignKey(
        Activity,
        on_delete=models.CASCADE,
        related_name='selected_in_trips'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['trip', 'activity'],
                name='unique_activity_per_trip'
            )
        ]

    def __str__(self):
        return (
            f"{self.trip.destination_record.destination_name} - "
            f"{self.activity.activity_name}"
        )


# Review Model
class Review(models.Model):
    trip = models.OneToOneField(
        Trip,
        on_delete=models.CASCADE,
        related_name='review'
    )
    rating = models.IntegerField()
    review_text = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(rating__gte=1) & models.Q(rating__lte=5),
                name='rating_between_1_and_5'
            )
        ]

    def __str__(self):
        return f"Review for {self.trip.destination_record.destination_name}"


# Profile Model
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    profile_picture = models.ImageField(
        upload_to='profile_pictures/',
        blank=True
    )

    def __str__(self):
        return self.user.username