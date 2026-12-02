
from django.contrib import admin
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
    StockMovement,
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
