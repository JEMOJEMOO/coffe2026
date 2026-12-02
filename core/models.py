from django.core.exceptions import ValidationError
from django.db import models
from django.contrib.auth.models import User


class Company(models.Model):
    name = models.CharField(max_length=200)
    trading_name = models.CharField(max_length=200, blank=True)
    registration_number = models.CharField(max_length=100, blank=True)
    tax_number = models.CharField(max_length=100, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    country = models.CharField(max_length=100, default="Rwanda")
    address = models.TextField(blank=True)

    base_currency = models.CharField(
        max_length=3,
        default="RWF",
        choices=[
            ("RWF", "Rwandan Franc"),
            ("USD", "US Dollar"),
        ]
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Location(models.Model):

    LOCATION_TYPES = [
        ("HEAD_OFFICE", "Head Office"),
        ("BRANCH", "Branch"),
        ("WASHING_STATION", "Washing Station"),
        ("PROCESSING_FACTORY", "Processing Factory"),
        ("ROASTING_FACILITY", "Roasting Facility"),
        ("WAREHOUSE", "Warehouse"),
        ("PORT", "Port"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="locations"
    )

    name = models.CharField(max_length=200)
    code = models.CharField(max_length=30)
    location_type = models.CharField(
        max_length=30,
        choices=LOCATION_TYPES
    )

    parent_location = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="child_locations"
    )

    country = models.CharField(max_length=100, default="Rwanda")
    province = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "code"],
                name="unique_location_code_per_company"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Department(models.Model):
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="departments"
    )

    name = models.CharField(max_length=150)
    code = models.CharField(max_length=30)
    description = models.TextField(blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "code"],
                name="unique_department_code_per_company"
            )
        ]

    def __str__(self):
        return self.name


class EmployeeProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="employee_profile"
    )

    employee_number = models.CharField(
        max_length=30,
        unique=True
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    primary_location = models.ForeignKey(
        Location,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    job_title = models.CharField(max_length=150)
    phone = models.CharField(max_length=30, blank=True)
    hire_date = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.employee_number} - {self.user.username}"


class Currency(models.Model):
    code = models.CharField(max_length=3, unique=True)
    name = models.CharField(max_length=100)
    symbol = models.CharField(max_length=10)
    decimal_places = models.PositiveSmallIntegerField(default=2)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} - {self.name}"


class ExchangeRate(models.Model):
    from_currency = models.ForeignKey(
        Currency,
        on_delete=models.PROTECT,
        related_name="exchange_rates_from"
    )

    to_currency = models.ForeignKey(
        Currency,
        on_delete=models.PROTECT,
        related_name="exchange_rates_to"
    )

    rate = models.DecimalField(max_digits=20, decimal_places=8)
    effective_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["from_currency", "to_currency", "effective_date"],
                name="unique_exchange_rate_per_day"
            ),
            models.CheckConstraint(
                condition=models.Q(rate__gt=0),
                name="exchange_rate_must_be_positive"
            ),
            models.CheckConstraint(
                condition=~models.Q(from_currency=models.F("to_currency")),
                name="exchange_currencies_must_differ"
            ),
        ]

    def __str__(self):
        return f"{self.from_currency} to {self.to_currency}: {self.rate}"


class Cooperative(models.Model):
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="cooperatives"
    )
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=30)
    registration_number = models.CharField(
        max_length=100,
        blank=True
    )
    contact_person = models.CharField(max_length=150)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    country = models.CharField(max_length=100, default="Rwanda")
    province = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    address = models.TextField(blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "code"],
                name="unique_cooperative_code_per_company"
            )
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"


class Farmer(models.Model):
    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="farmers"
    )
    farmer_number = models.CharField(max_length=30)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=30, blank=True)
    country = models.CharField(max_length=100, default="Rwanda")
    province = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    sector = models.CharField(max_length=100, blank=True)
    cell = models.CharField(max_length=100, blank=True)
    village = models.CharField(max_length=100, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "farmer_number"],
                name="unique_farmer_number_per_company"
            )
        ]

    def __str__(self):
        return f"{self.farmer_number} - {self.first_name} {self.last_name}"


class CooperativeMembership(models.Model):
    farmer = models.ForeignKey(
        Farmer,
        on_delete=models.CASCADE,
        related_name="memberships"
    )
    cooperative = models.ForeignKey(
        Cooperative,
        on_delete=models.CASCADE,
        related_name="memberships"
    )
    membership_number = models.CharField(max_length=50, blank=True)
    joined_date = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["farmer", "cooperative"],
                name="unique_farmer_cooperative_membership"
            )
        ]

    def __str__(self):
        return f"{self.farmer} - {self.cooperative}"

