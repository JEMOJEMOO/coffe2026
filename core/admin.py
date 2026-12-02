from django.contrib import admin
from .models import (
    Company,
    Currency,
    Department,
    ExchangeRate,
    Location,
    EmployeeProfile,
)

admin.site.register(Company)
admin.site.register(Currency)
admin.site.register(Department)
admin.site.register(ExchangeRate)
admin.site.register(Location)
admin.site.register(EmployeeProfile)
