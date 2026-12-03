from collections import defaultdict
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction

from .models import (
    CoffeeStock,
    ProcessingBatch,
    StockMovement,
)
