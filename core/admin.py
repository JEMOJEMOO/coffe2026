
from django.contrib import admin

from .models import (
    Company,
    Location,
    Department,
    EmployeeProfile,
    Currency,
    ExchangeRate
)


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "country",
        "base_currency",
        "created_at"
    )

    search_fields = ("name", "registration_number")


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "code",
        "location_type",
        "company",
        "country",
        "is_active"
    )

    list_filter = (
        "location_type",
        "country",
        "is_active"
    )

    search_fields = ("name", "code")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "code",
        "company",
        "is_active"
    )

    search_fields = ("name", "code")


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):

    list_display = (
        "employee_number",
        "user",
        "department",
        "primary_location",
        "job_title",
        "is_active"
    )

    list_filter = (
        "department",
        "primary_location",
        "is_active"
    )

    search_fields = (
        "employee_number",
        "user__username",
        "user__first_name",
        "user__last_name"
    )


@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):

    list_display = (
        "code",
        "name",
        "symbol",
        "is_active"
    )


@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):

    list_display = (
        "from_currency",
        "to_currency",
        "rate",
        "effective_date"
    )

    list_filter = ("effective_date",)
