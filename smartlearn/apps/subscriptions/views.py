from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import SubscriptionPlan, UserSubscription


@login_required
def plan_list(request):
    plans = SubscriptionPlan.objects.filter(is_active=True).order_by('price_monthly')
    current = None
    try:
        current = request.user.subscription
    except UserSubscription.DoesNotExist:
        pass
    return render(request, 'subscriptions/plans.html', {
        'plans': plans,
        'current': current,
    })


@login_required
def subscribe(request, plan_name):
    if request.method != 'POST':
        return redirect('subscriptions:plans')

    plan = get_object_or_404(SubscriptionPlan, name=plan_name, is_active=True)
    billing = request.POST.get('billing', 'monthly')

    sub, created = UserSubscription.objects.update_or_create(
        user=request.user,
        defaults={
            'plan': plan,
            'billing_cycle': billing,
            'status': 'active',
        }
    )
    action = "subscribed to" if created else "switched to"
    messages.success(request, f"✅ Successfully {action} {plan.display_name}!")
    return redirect('subscriptions:plans')
