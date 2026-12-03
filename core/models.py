from decimal import Decimal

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


class CoffeePurchase(models.Model):

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("CONFIRMED", "Confirmed"),
        ("RECEIVED", "Received"),
        ("CANCELLED", "Cancelled"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        related_name="coffee_purchases"
    )

    purchase_number = models.CharField(max_length=50)

    farmer = models.ForeignKey(
        Farmer,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="coffee_purchases"
    )

    cooperative = models.ForeignKey(
        Cooperative,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="coffee_purchases"
    )

    purchase_date = models.DateField()

    receiving_location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="coffee_purchases"
    )

    currency = models.ForeignKey(
        Currency,
        on_delete=models.PROTECT
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="DRAFT"
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "purchase_number"],
                name="unique_purchase_number_per_company"
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(farmer__isnull=False, cooperative__isnull=True)
                    | models.Q(farmer__isnull=True, cooperative__isnull=False)
                ),
                name="purchase_has_exactly_one_supplier"
            ),
        ]

    def clean(self):
        super().clean()

        if self.farmer and self.farmer.company_id != self.company_id:
            raise ValidationError(
                "The farmer must belong to the selected company."
            )

        if self.cooperative and self.cooperative.company_id != self.company_id:
            raise ValidationError(
                "The cooperative must belong to the selected company."
            )

        if (
            self.receiving_location
            and self.receiving_location.company_id != self.company_id
        ):
            raise ValidationError(
                "The receiving location must belong to the selected company."
            )

    @property
    def total_amount(self):
        return sum(
            (item.line_total for item in self.items.all()),
            start=0
        )

    def __str__(self):
        return self.purchase_number


class CoffeePurchaseItem(models.Model):

    COFFEE_FORM_CHOICES = [
    ("CHERRY", "Coffee Cherries"),
    ("PULPED", "Pulped Coffee"),
    ("FERMENTED_PARCHMENT", "Fermented Parchment"),
    ("WASHED_PARCHMENT", "Washed Parchment"),
    ("DRY_PARCHMENT", "Dry Parchment"),
    ("GREEN", "Green Coffee Beans"),
    ("ROASTED", "Roasted Coffee"),
]

    purchase = models.ForeignKey(
        CoffeePurchase,
        on_delete=models.CASCADE,
        related_name="items"
    )

    coffee_form = models.CharField(
        max_length=20,
        choices=COFFEE_FORM_CHOICES
    )

    quantity_kg = models.DecimalField(
        max_digits=14,
        decimal_places=3
    )

    unit_price = models.DecimalField(
        max_digits=14,
        decimal_places=2
    )

    @property
    def line_total(self):
        return self.quantity_kg * self.unit_price

    def clean(self):
        super().clean()

                # Validate processing batch status transitions
        if self.pk:
            previous_status = (
                ProcessingBatch.objects
                .filter(pk=self.pk)
                .values_list("status", flat=True)
                .first()
            )

            allowed_transitions = {
                "DRAFT": ["IN_PROGRESS", "CANCELLED"],
                "IN_PROGRESS": ["COMPLETED", "CANCELLED"],
                "COMPLETED": [],
                "CANCELLED": [],
            }

            if (
                previous_status
                and self.status != previous_status
                and self.status not in allowed_transitions.get(
                    previous_status, []
                )
            ):
                raise ValidationError({
                    "status": (
                        f"A batch cannot move from "
                        f"{previous_status} to {self.status}."
                    )
                })

        if self.quantity_kg is not None and self.quantity_kg <= 0:
            raise ValidationError("Quantity must be greater than zero.")

        if self.unit_price is not None and self.unit_price < 0:
            raise ValidationError("Unit price cannot be negative.")

    def __str__(self):
        return f"{self.purchase.purchase_number} - {self.get_coffee_form_display()}"
[
    ("CHERRY", "Coffee Cherries"),
    ("PULPED", "Pulped Coffee"),
    ("FERMENTED_PARCHMENT", "Fermented Parchment"),
    ("WASHED_PARCHMENT", "Washed Parchment"),
    ("DRY_PARCHMENT", "Dry Parchment"),
    ("GREEN", "Green Coffee Beans"),
    ("ROASTED", "Roasted Coffee"),
]


class CoffeeStock(models.Model):

    COFFEE_FORM_CHOICES = [
        ("CHERRY", "Coffee Cherries"),
        ("PULPED", "Pulped Coffee"),
        ("FERMENTED_PARCHMENT", "Fermented Parchment"),
        ("WASHED_PARCHMENT", "Washed Parchment"),
        ("DRY_PARCHMENT", "Dry Parchment"),
        ("GREEN", "Green Coffee Beans"),
        ("ROASTED", "Roasted Coffee"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE
    )

    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT
    )

    coffee_form = models.CharField(
        max_length=20,
        choices=COFFEE_FORM_CHOICES
    )

    quantity_kg = models.DecimalField(
        max_digits=14,
        decimal_places=3,
        default=0
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["company", "location", "coffee_form"],
                name="unique_coffee_stock_per_location"
            ),
            models.CheckConstraint(
                condition=models.Q(quantity_kg__gte=0),
                name="coffee_stock_cannot_be_negative"
            ),
        ]

    def __str__(self):
        return f"{self.location} - {self.coffee_form}: {self.quantity_kg} kg"


class StockMovement(models.Model):

    MOVEMENT_CHOICES = [
        ("RECEIVE", "Coffee Received"),
        ("ISSUE", "Coffee Issued"),
        ("TRANSFER_IN", "Transfer In"),
        ("TRANSFER_OUT", "Transfer Out"),
        ("PROCESSING_IN", "Processing Output"),
        ("PROCESSING_OUT", "Processing Input"),
        ("ADJUSTMENT_IN", "Stock Adjustment In"),
        ("ADJUSTMENT_OUT", "Stock Adjustment Out"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE
    )

    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT
    )

    coffee_form = models.CharField(
        max_length=20,
        choices=CoffeeStock.COFFEE_FORM_CHOICES
    )

    movement_type = models.CharField(
        max_length=20,
        choices=MOVEMENT_CHOICES
    )

    quantity_kg = models.DecimalField(
        max_digits=14,
        decimal_places=3
    )

    purchase = models.ForeignKey(
        CoffeePurchase,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="stock_movements"
    )

    processing_batch = models.ForeignKey(
        ProcessingBatch,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="stock_movements"
    )

    adjustment = models.ForeignKey(
        "StockAdjustment",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="stock_movements"
    )

     created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_stock_movements"
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity_kg__gt=0),
                name="stock_movement_quantity_must_be_positive"
            ),
        ]

    def __str__(self):
        return (
            f"{self.get_movement_type_display()} - "
            f"{self.coffee_form} - {self.quantity_kg} kg"
        )
        
# ==========================================
# COFFEE PROCESSING AND PRODUCTION
# ==========================================

PROCESSING_COFFEE_FORM_CHOICES = [
    ("CHERRY", "Coffee Cherries"),
    ("PULPED", "Pulped Coffee"),
    ("FERMENTED_PARCHMENT", "Fermented Parchment"),
    ("WASHED_PARCHMENT", "Washed Parchment"),
    ("DRY_PARCHMENT", "Dry Parchment"),
    ("GREEN", "Green Coffee Beans"),
    ("ROASTED", "Roasted Coffee"),
]
# ==========================================
# PRODUCTION EQUIPMENT
# ==========================================

class ProcessingEquipment(models.Model):

    EQUIPMENT_TYPES = [
        ("PULPING_MACHINE", "Pulping Machine"),
        ("FERMENTATION_TANK", "Fermentation Tank"),
        ("WASHING_UNIT", "Washing Unit"),
        ("MECHANICAL_DRYER", "Mechanical Dryer"),
        ("HULLER", "Coffee Huller"),
        ("SORTING_MACHINE", "Sorting and Grading Machine"),
        ("ROASTER", "Coffee Roaster"),
        ("BLENDER", "Coffee Blender"),
        ("OTHER", "Other Equipment"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        related_name="processing_equipment"
    )

    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="processing_equipment"
    )

    equipment_code = models.CharField(max_length=50)

    name = models.CharField(max_length=150)

    equipment_type = models.CharField(
        max_length=30,
        choices=EQUIPMENT_TYPES
    )

    capacity_kg = models.DecimalField(
        max_digits=14,
        decimal_places=3,
        null=True,
        blank=True
    )

    active = models.BooleanField(default=True)

    installation_date = models.DateField(
        null=True,
        blank=True
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

        constraints = [
            models.UniqueConstraint(
                fields=["company", "equipment_code"],
                name="unique_equipment_code_per_company"
            )
        ]

    def clean(self):
        super().clean()

        if (
            self.company_id
            and self.location_id
            and self.location.company_id != self.company_id
        ):
            raise ValidationError(
                "Equipment location must belong to the selected company."
            )

        if self.capacity_kg is not None and self.capacity_kg <= 0:
            raise ValidationError(
                "Equipment capacity must be greater than zero."
            )

    def __str__(self):
        return f"{self.equipment_code} - {self.name}"
class ProcessingBatch(models.Model):

    PROCESS_TYPES = [
       ("PULPING", "Pulping"),
    ("FERMENTATION", "Fermentation"),
    ("WASHING", "Washing"),
    ("DRYING", "Mechanical Drying"),
    ("HULLING", "Hulling"),
    ("SORTING", "Sorting and Grading"),
    ("ROASTING", "Roasting"),
    ("BLENDING", "Blending"),
    ("OTHER", "Other Processing"),
    ]

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("IN_PROGRESS", "In Progress"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        related_name="processing_batches"
    )

    batch_number = models.CharField(max_length=50)

    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="processing_batches"
    )
    equipment = models.ForeignKey(
    ProcessingEquipment,
    on_delete=models.PROTECT,
    null=True,
    blank=True,
    related_name="processing_batches"
)
    process_type = models.CharField(
        max_length=20,
        choices=PROCESS_TYPES
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="DRAFT"
    )

    supervisor = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="supervised_batches"
    )

    recorded_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="recorded_processing_batches"
    )

    start_time = models.DateTimeField(
        null=True,
        blank=True
    )

    end_time = models.DateTimeField(
        null=True,
        blank=True
    )

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["company", "batch_number"],
                name="unique_processing_batch_per_company"
            )
        ]

    def clean(self):
        super().clean()

        if (
            self.location_id
            and self.company_id
            and self.location.company_id != self.company_id
        ):
            raise ValidationError(
                "The processing location must belong to the selected company."
            )

        if self.start_time and self.end_time:
            if self.end_time < self.start_time:
                raise ValidationError(
                    "End time cannot be earlier than start time."
                )

    @property
    def total_input_kg(self):
        return sum(
            (item.quantity_kg for item in self.inputs.all()),
            0
        )

    @property
    def total_output_kg(self):
        return sum(
            (item.quantity_kg for item in self.outputs.all()),
            0
        )
            @property
    def total_input_kg(self):
        return sum(
            (item.quantity_kg for item in self.inputs.all()),
            0
        )

    @property
    def total_output_kg(self):
        return sum(
            (item.quantity_kg for item in self.outputs.all()),
            0
        )

    @property
    def weight_difference_kg(self):
        return self.total_input_kg - self.total_output_kg

    @property
    def yield_percentage(self):
        if self.total_input_kg <= 0:
            return Decimal("0.00")

        return (
            self.total_output_kg / self.total_input_kg
        ) * Decimal("100")

    @property
    def loss_percentage(self):
        if self.total_input_kg <= 0:
            return Decimal("0.00")

        return (
            self.weight_difference_kg / self.total_input_kg
        ) * Decimal("100")

    def __str__(self):
        return f"{self.batch_number} - {self.get_process_type_display()}"

    def __str__(self):
        return f"{self.batch_number} - {self.get_process_type_display()}"


class ProcessingInput(models.Model):

    batch = models.ForeignKey(
        ProcessingBatch,
        on_delete=models.PROTECT,
        related_name="inputs"
    )

    coffee_form = models.CharField(
        max_length=20,
        choices=PROCESSING_COFFEE_FORM_CHOICES
    )

    quantity_kg = models.DecimalField(
        max_digits=14,
        decimal_places=3
    )

    notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity_kg__gt=0),
                name="processing_input_quantity_positive"
            )
        ]

    def clean(self):
        super().clean()

        if self.quantity_kg is not None and self.quantity_kg <= 0:
            raise ValidationError(
                "Processing input quantity must be greater than zero."
            )

    def __str__(self):
        return (
            f"{self.batch.batch_number} - "
            f"Input: {self.coffee_form} - {self.quantity_kg} kg"
        )
        

class ProcessingOutput(models.Model):

    batch = models.ForeignKey(
        ProcessingBatch,
        on_delete=models.PROTECT,
        related_name="outputs"
    )

    coffee_form = models.CharField(
        max_length=20,
        choices=PROCESSING_COFFEE_FORM_CHOICES
    )

    quantity_kg = models.DecimalField(
        max_digits=14,
        decimal_places=3
    )

    notes = models.TextField(blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity_kg__gt=0),
                name="processing_output_quantity_positive"
            )
        ]

    def clean(self):
        super().clean()

        if self.quantity_kg is not None and self.quantity_kg <= 0:
            raise ValidationError(
                "Processing output quantity must be greater than zero."
            )

    def __str__(self):
        return (
            f"{self.batch.batch_number} - "
            f"Output: {self.coffee_form} - {self.quantity_kg} kg"
        )

class StockAdjustment(models.Model):

    ADJUSTMENT_TYPE_CHOICES = [
        ("IN", "Adjustment In"),
        ("OUT", "Adjustment Out"),
    ]

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("APPROVED", "Approved"),
        ("POSTED", "Posted"),
        ("CANCELLED", "Cancelled"),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.PROTECT,
        related_name="stock_adjustments"
    )

    adjustment_number = models.CharField(max_length=50)

    location = models.ForeignKey(
        Location,
        on_delete=models.PROTECT,
        related_name="stock_adjustments"
    )

    coffee_form = models.CharField(
        max_length=20,
        choices=CoffeeStock.COFFEE_FORM_CHOICES
    )

    adjustment_type = models.CharField(
        max_length=10,
        choices=ADJUSTMENT_TYPE_CHOICES
    )

    quantity_kg = models.DecimalField(
        max_digits=14,
        decimal_places=3
    )

    reason = models.TextField()

    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default="DRAFT"
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_stock_adjustments"
    )

    approved_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="approved_stock_adjustments"
    )

    posted_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="posted_stock_adjustments"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    approved_at = models.DateTimeField(
        null=True,
        blank=True
    )

    posted_at = models.DateTimeField(
        null=True,
        blank=True
    )

    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

        constraints = [
            models.UniqueConstraint(
                fields=["company", "adjustment_number"],
                name="unique_stock_adjustment_number_per_company"
            ),
            models.CheckConstraint(
                condition=models.Q(quantity_kg__gt=0),
                name="stock_adjustment_quantity_must_be_positive"
            ),
        ]

    def clean(self):
        super().clean()

        if (
            self.company_id
            and self.location_id
            and self.location.company_id != self.company_id
        ):
            raise ValidationError(
                "The selected location must belong to the selected company."
            )

        if self.quantity_kg is not None and self.quantity_kg <= 0:
            raise ValidationError(
                "Adjustment quantity must be greater than zero."
            )

        if not self.reason or not self.reason.strip():
            raise ValidationError(
                "A reason is required for every stock adjustment."
            )

    def __str__(self):
        return (
            f"{self.adjustment_number} - "
            f"{self.get_adjustment_type_display()} - "
            f"{self.coffee_form} - {self.quantity_kg} kg"
        )
