
from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def dashboard(request):

    context = {
        'total_farmers': 0,
        'total_suppliers': 0,
        'coffee_purchased': 0,
        'coffee_inventory': 0,
        'production': 0,
        'total_customers': 0,
        'pending_orders': 0,
        'total_revenue': 0,

    }

    return render(
        request,
        'core/dashboard.html',
        context
    )
