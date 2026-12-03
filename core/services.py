from collections import defaultdict
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import (
    CoffeeStock,
    ProcessingBatch,
    StockAdjustment,
    StockMovement,
)

def post_processing_batch_to_inventory(batch_id, user=None):
    with transaction.atomic():

        # Lock the processing batch to prevent duplicate posting
        batch = (
            ProcessingBatch.objects
            .select_for_update()
            .get(pk=batch_id)
        )

        if batch.status != "COMPLETED":
            raise ValidationError(
                "Only completed processing batches can update inventory."
            )

        # Prevent duplicate inventory posting
        if StockMovement.objects.filter(
            processing_batch=batch
        ).exists():
            raise ValidationError(
                "This processing batch has already been posted to inventory."
            )

        # Confirm that the batch has inputs and outputs
        inputs = list(batch.inputs.all())
        outputs = list(batch.outputs.all())

        if not inputs or not outputs:
            raise ValidationError(
                "The batch must have at least one input and one output."
            )

        # Group input quantities by coffee form
        input_totals = defaultdict(lambda: Decimal("0.000"))

        for item in inputs:
            input_totals[item.coffee_form] += item.quantity_kg

        # Lock existing stock records for input coffee
        input_stocks = {
            stock.coffee_form: stock
            for stock in CoffeeStock.objects.select_for_update().filter(
                company=batch.company,
                location=batch.location,
                coffee_form__in=input_totals.keys()
            )
        }

        # Check available stock before making any changes
        for coffee_form, required_quantity in input_totals.items():

            stock = input_stocks.get(coffee_form)

            if stock is None or stock.quantity_kg < required_quantity:
                available = (
                    stock.quantity_kg
                    if stock
                    else Decimal("0.000")
                )

                raise ValidationError(
                    f"Insufficient stock for {coffee_form}. "
                    f"Required: {required_quantity} kg. "
                    f"Available: {available} kg."
                )

        # Deduct all processing inputs
        for coffee_form, required_quantity in input_totals.items():

            stock = input_stocks[coffee_form]
            stock.quantity_kg -= required_quantity
            stock.save(update_fields=["quantity_kg", "updated_at"])

        # Record input movements
        for item in inputs:
            StockMovement.objects.create(
                company=batch.company,
                location=batch.location,
                coffee_form=item.coffee_form,
                movement_type="PROCESSING_OUT",
                quantity_kg=item.quantity_kg,
                processing_batch=batch,
                created_by=user,
                notes=f"Input consumed by processing batch {batch.batch_number}. "
                      f"{item.notes}"
            )

        # Add processing outputs to stock
        for item in outputs:

            stock, created = CoffeeStock.objects.get_or_create(
                company=batch.company,
                location=batch.location,
                coffee_form=item.coffee_form,
                defaults={
                    "quantity_kg": Decimal("0.000")
                }
            )

            # Lock the output stock record
            stock = CoffeeStock.objects.select_for_update().get(pk=stock.pk)

            stock.quantity_kg += item.quantity_kg
            stock.save(update_fields=["quantity_kg", "updated_at"])

            # Record output movement
            StockMovement.objects.create(
                company=batch.company,
                location=batch.location,
                coffee_form=item.coffee_form,
                movement_type="PROCESSING_IN",
                quantity_kg=item.quantity_kg,
                processing_batch=batch,
                created_by=user,
                notes=f"Output produced by processing batch {batch.batch_number}. "
                      f"{item.notes}"
            )


@transaction.atomic
def approve_stock_adjustment(adjustment_id, user):
    if user is None or not user.is_authenticated:
        raise ValidationError(
            "An authenticated user is required to approve adjustments."
        )

    adjustment = (
        StockAdjustment.objects
        .select_for_update()
        .get(pk=adjustment_id)
    )

    if adjustment.status != "DRAFT":
        raise ValidationError(
            "Only draft adjustments can be approved."
        )

    adjustment.full_clean()

    adjustment.status = "APPROVED"
    adjustment.approved_by = user
    adjustment.approved_at = timezone.now()

    adjustment.save(
        update_fields=[
            "status",
            "approved_by",
            "approved_at",
        ]
    )

    return adjustment


@transaction.atomic
def post_stock_adjustment(adjustment_id, user):
    if user is None or not user.is_authenticated:
        raise ValidationError(
            "An authenticated user is required to post adjustments."
        )

    adjustment = (
        StockAdjustment.objects
        .select_for_update()
        .get(pk=adjustment_id)
    )

    if adjustment.status != "APPROVED":
        raise ValidationError(
            "Only approved adjustments can be posted."
        )

    adjustment.full_clean()

    if adjustment.adjustment_type == "IN":

        stock, created = CoffeeStock.objects.get_or_create(
            company=adjustment.company,
            location=adjustment.location,
            coffee_form=adjustment.coffee_form,
            defaults={
                "quantity_kg": Decimal("0.000")
            }
        )

        stock = (
            CoffeeStock.objects
            .select_for_update()
            .get(pk=stock.pk)
        )

        stock.quantity_kg += adjustment.quantity_kg

        movement_type = "ADJUSTMENT_IN"

    elif adjustment.adjustment_type == "OUT":

        stock = (
            CoffeeStock.objects
            .select_for_update()
            .filter(
                company=adjustment.company,
                location=adjustment.location,
                coffee_form=adjustment.coffee_form
            )
            .first()
        )

        if stock is None or stock.quantity_kg < adjustment.quantity_kg:
            available = (
                stock.quantity_kg
                if stock
                else Decimal("0.000")
            )

            raise ValidationError(
                f"Insufficient stock for adjustment. "
                f"Required: {adjustment.quantity_kg} kg. "
                f"Available: {available} kg."
            )

        stock.quantity_kg -= adjustment.quantity_kg

        movement_type = "ADJUSTMENT_OUT"

    else:
        raise ValidationError(
            "Invalid stock adjustment type."
        )

    stock.save(update_fields=["quantity_kg", "updated_at"])

    StockMovement.objects.create(
        company=adjustment.company,
        location=adjustment.location,
        coffee_form=adjustment.coffee_form,
        movement_type=movement_type,
        quantity_kg=adjustment.quantity_kg,
        adjustment=adjustment,
        created_by=user,
        notes=(
            f"Stock adjustment {adjustment.adjustment_number}. "
            f"Reason: {adjustment.reason}. "
            f"{adjustment.notes}"
        )
    )

    adjustment.status = "POSTED"
    adjustment.posted_by = user
    adjustment.posted_at = timezone.now()

    adjustment.save(
        update_fields=[
            "status",
            "posted_by",
            "posted_at",
        ]
    )

    return adjustment

