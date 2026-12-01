
from django.db import models
from django.contrib.auth.models import User


# =====================================
# 1. COMPANY
# =====================================

class Company(models.Model):

    name = models.CharField(max_length=200)
    trading_name = models.CharField(
        max_length=200,
        blank=True
    )

    registration_number = models.CharField(
        max_length=100,
        blank=True
    )

    tax_number = models.CharField(
        max_length=100,
        blank=True
    )

    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)

    country = models.CharField(
        max_length=100,
        default="Rwanda"
    )

    address = models.TextField(blank=True)

    BASE_CURRENCIES = [
        ("RWF", "Rwandan Franc"),
        ("USD", "US Dollar"),
    ]

    base_currency = models.CharField(
        max_length=3,
        choices=BASE_CURRENCIES,
        default="RWF"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name


# =====================================
# 2. COMPANY LOCATIONS
# =====================================

class Location(models.Model):

    LOCATION_TYPES = [
        ("HEAD_OFFICE", "Head Office"),
        ("BRANCH", "Branch"),
        ("WASHING_STATION", "Washing Station"),
        ("PROCESSING_FACTORY", "Processing Factory"),
        ("ROASTING_FACILITY", "Roasting Facility"),
        ("WAREHOUSE", "Warehouse"),
        ("PORT", "Port / Export Facility"),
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
        related_name="sub_locations"
    )

    country = models.CharField(max_length=100)

    province = models.CharField(max_length=100, blank=True)

    district = models.CharField(max_length=100, blank=True)

    address = models.TextField(blank=True)

    phone = models.CharField(max_length=30, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "code"],
                name="unique_location_code_per_company"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.code})"


# =====================================
# 3. DEPARTMENTS
# =====================================

class Department(models.Model):

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name="departments"
    )

    name = models.CharField(max_length=150)

    code = models.CharField(max_length=30)

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "code"],
                name="unique_department_code_per_company"
            )
        ]

    def __str__(self):
        return self.name


# =====================================
# 4. EMPLOYEE PROFILES
# =====================================

class EmployeeProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="employee_profile"
    )

    employee_number = models.CharField(
        max_length=50,
        unique=True
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="employees"
    )

    primary_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="employees"
    )

    job_title = models.CharField(max_length=150)

    phone = models.CharField(max_length=30, blank=True)

    hire_date = models.DateField(null=True, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee_number} - {self.user.username}"


# =====================================
# 5. CURRENCIES
# =====================================

class Currency(models.Model):

    code = models.CharField(
        max_length=3,
        unique=True
    )

    name = models.CharField(max_length=100)

    symbol = models.CharField(max_length=10)

    decimal_places = models.PositiveSmallIntegerField(default=2)

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} - {self.name}"


# =====================================
# 6. EXCHANGE RATES
# =====================================

class ExchangeRate(models.Model):

    from_currency = models.ForeignKey(
        Currency,
        on_delete=models.PROTECT,
        related_name="outgoing_rates"
    )

    to_currency = models.ForeignKey(
        Currency,
        on_delete=models.PROTECT,
        related_name="incoming_rates"
    )

    rate = models.DecimalField(
        max_digits=18,
        decimal_places=6
    )

    effective_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-effective_date"]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "from_currency",
                    "to_currency",
                    "effective_date"
                ],
                name="unique_currency_rate_per_day"
            ),
            models.CheckConstraint(
                condition=models.Q(rate__gt=0),
                name="exchange_rate_must_be_positive"
            ),
            models.CheckConstraint(
                condition=~models.Q(from_currency=models.F("to_currency")),
                name="exchange_currencies_must_differ"
            )
        ]

    def __str__(self):
        return (
            f"1 {self.from_currency.code} = "
            f"{self.rate} {self.to_currency.code}"
        )
