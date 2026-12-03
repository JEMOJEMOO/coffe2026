
from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import redirect

from .services import post_processing_batch_to_inventory
from .models import (
    Company,
    Currency,
    Department,
    ExchangeRate,
    Location,
    EmployeeProfile,
    Cooperative,
    Farmer,
    CooperativeMembership,
    CoffeePurchase,
    CoffeePurchaseItem,
    CoffeeStock,
    StockAdjustment,
    StockMovement,
    ProcessingEquipment,
    ProcessingBatch,
    ProcessingInput,
    ProcessingOutput,
)

admin.site.register(Company)
admin.site.register(Currency)
admin.site.register(Department)
admin.site.register(ExchangeRate)
admin.site.register(Location)
admin.site.register(EmployeeProfile)
admin.site.register(Cooperative)
admin.site.register(Farmer)
admin.site.register(CooperativeMembership)

class CoffeePurchaseItemInline(admin.TabularInline):
    model = CoffeePurchaseItem
    extra = 1

@admin.register(CoffeePurchase)
class CoffeePurchaseAdmin(admin.ModelAdmin):
    list_display = (
        "purchase_number",
        "company",
        "purchase_date",
        "farmer",
        "cooperative",
        "receiving_location",
        "currency",
        "status",
    )

list_filter = ("status", "currency", "purchase_date")

    search_fields = (
         "purchase_number",
        "farmer__first_name",
         "farmer__last_name",
         "cooperative__name",
    )

 inlines = [CoffeePurchaseItemInline]
@admin.register(CoffeeStock)
class CoffeeStockAdmin(admin.ModelAdmin):

    list_display = (
        "company",
        "location",
        "coffee_form",
        "quantity_kg",
        "updated_at",
    )

    list_filter = (
        "company",
        "location",
        "coffee_form",
    )


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):

    list_display = (
        "company",
        "location",
        "coffee_form",
        "movement_type",
        "quantity_kg",
        "created_at",
    )

    list_filter = (
        "company",
        "location",
        "coffee_form",
        "movement_type",
    )

    search_fields = (
        "notes",
        "purchase__purchase_number",
    )
# ==========================================
# COFFEE PROCESSING AND PRODUCTION
# ==========================================

class ProcessingInputInline(admin.TabularInline):
    model = ProcessingInput
    extra = 1

    def has_add_permission(self, request, obj=None):
        return obj is None or obj.status not in ("COMPLETED", "CANCELLED")

    def has_change_permission(self, request, obj=None):
        return obj is None or obj.status not in ("COMPLETED", "CANCELLED")

    def has_delete_permission(self, request, obj=None):
        return obj is None or obj.status not in ("COMPLETED", "CANCELLED")


class ProcessingOutputInline(admin.TabularInline):
    model = ProcessingOutput
    extra = 1

    def has_add_permission(self, request, obj=None):
        return obj is None or obj.status not in ("COMPLETED", "CANCELLED")

    def has_change_permission(self, request, obj=None):
        return obj is None or obj.status not in ("COMPLETED", "CANCELLED")

    def has_delete_permission(self, request, obj=None):
        return obj is None or obj.status not in ("COMPLETED", "CANCELLED")


@admin.register(ProcessingBatch)
    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        try:
            with transaction.atomic():
                return super().changeform_view(
                    request,
                    object_id,
                    form_url,
                    extra_context
                )

        except ValidationError as error:
            self.message_user(
                request,
                "Inventory posting failed: " + "; ".join(error.messages),
                level=messages.ERROR
            )
            return redirect(request.path)

    def save_model(self, request, obj, form, change):
        if change:
            obj._previous_status = (
                ProcessingBatch.objects
                .filter(pk=obj.pk)
                .values_list("status", flat=True)
                .first()
            )
        else:
            obj._previous_status = None

        super().save_model(request, obj, form, change)

    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)

        previous_status = getattr(
            form.instance,
            "_previous_status",
            None
        )

        if (
            previous_status != "COMPLETED"
            and form.instance.status == "COMPLETED"
        ):
            post_processing_batch_to_inventory(
    form.instance.pk,
    user=request.user
        )
    def get_readonly_fields(self, request, obj=None):
        if obj and obj.status in ("COMPLETED", "CANCELLED"):
            return [
                field.name
                for field in self.model._meta.fields
            ]

        return self.readonly_fields
    def get_readonly_fields(self, request, obj=None):
        if obj and obj.status in ("COMPLETED", "CANCELLED"):
            return [
                field.name
                for field in self.model._meta.fields
            ]

        return self.readonly_fields

    list_display = (
        "batch_number",
        "company",
        "location",
        "equipment",
        "process_type",
        "status",
        "total_input_kg",
        "total_output_kg",
        "weight_difference_kg",
        "yield_percentage",
        "loss_percentage",
        "supervisor",
        "start_time",
        "end_time",
    )
    @admin.display(description="Input (kg)")
    def total_input_kg(self, obj):
        return obj.total_input_kg

    @admin.display(description="Output (kg)")
    def total_output_kg(self, obj):
        return obj.total_output_kg

    @admin.display(description="Weight Difference (kg)")
    def weight_difference_kg(self, obj):
        return obj.weight_difference_kg

    @admin.display(description="Yield (%)")
    def yield_percentage(self, obj):
        return round(obj.yield_percentage, 2)

    @admin.display(description="Loss (%)")
    def loss_percentage(self, obj):
        return round(obj.loss_percentage, 2)

    list_filter = (
        "company",
        "location",
        "process_type",
        "status",
    )

    search_fields = (
        "batch_number",
        "notes",
    )

    inlines = [
        ProcessingInputInline,
        ProcessingOutputInline,
    ]


@admin.register(ProcessingInput)
class ProcessingInputAdmin(admin.ModelAdmin):

    list_display = (
        "batch",
        "coffee_form",
        "quantity_kg",
    )

    list_filter = (
        "coffee_form",
    )

    search_fields = (
        "batch__batch_number",
    )

    def has_change_permission(self, request, obj=None):
        if obj and obj.batch.status in ("COMPLETED", "CANCELLED"):
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj and obj.batch.status in ("COMPLETED", "CANCELLED"):
            return False
        return super().has_delete_permission(request, obj)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "batch":
            kwargs["queryset"] = ProcessingBatch.objects.exclude(
                status__in=("COMPLETED", "CANCELLED")
            )
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

@admin.register(ProcessingOutput)
class ProcessingOutputAdmin(admin.ModelAdmin):

    list_display = (
        "batch",
        "coffee_form",
        "quantity_kg",
    )

    list_filter = (
        "coffee_form",
    )

    search_fields = (
        "batch__batch_number",
    )

    def has_change_permission(self, request, obj=None):
        if obj and obj.batch.status in ("COMPLETED", "CANCELLED"):
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        if obj and obj.batch.status in ("COMPLETED", "CANCELLED"):
            return False
        return super().has_delete_permission(request, obj)

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        if db_field.name == "batch":
            kwargs["queryset"] = ProcessingBatch.objects.exclude(
                status__in=("COMPLETED", "CANCELLED")
            )
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
    )
    # ==========================================
# PROCESSING EQUIPMENT
# ==========================================

@admin.register(ProcessingEquipment)
class ProcessingEquipmentAdmin(admin.ModelAdmin):

    list_display = (
        "equipment_code",
        "name",
        "company",
        "location",
        "equipment_type",
        "capacity_kg",
        "active",
    )

    list_filter = (
        "company",
        "location",
        "equipment_type",
        "active",
    )

    search_fields = (
        "equipment_code",
        "name",
    )

@admin.register(StockAdjustment)
class StockAdjustmentAdmin(admin.ModelAdmin):

    list_display = (
        "adjustment_number",
        "company",
        "location",
        "coffee_form",
        "adjustment_type",
        "quantity_kg",
        "status",
        "created_by",
        "created_at",
    )

    list_filter = (
        "status",
        "adjustment_type",
        "coffee_form",
        "location",
    )

    search_fields = (
        "adjustment_number",
        "reason",
        "company__name",
        "location__name",
    )

    readonly_fields = (
        "created_by",
        "created_at",
        "approved_by",
        "approved_at",
        "posted_by",
        "posted_at",
    )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user

        super().save_model(request, obj, form, change)
