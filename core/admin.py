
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
