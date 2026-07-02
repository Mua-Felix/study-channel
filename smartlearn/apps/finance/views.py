import requests
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.utils import timezone
from .models import Payment, FeeStructure


@login_required
def payment_list(request):
    if request.user.is_staff or request.user.role == 'admin':
        payments = Payment.objects.all().select_related('user').order_by('-created_at')
    else:
        payments = Payment.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'finance/payment_list.html', {'payments': payments})


@login_required
def initiate_payment(request):
    fees = FeeStructure.objects.filter(is_active=True)
    if request.method == 'POST':
        fee_id = request.POST.get('fee_id')
        payment_method = request.POST.get('payment_method', 'mtn_momo')
        phone = request.POST.get('phone_number', '').strip()

        fee = get_object_or_404(FeeStructure, pk=fee_id)
        payment = Payment.objects.create(
            user=request.user,
            fee=fee,
            amount=fee.amount,
            currency='XAF',
            payment_method=payment_method,
            phone_number=phone,
            description=f"Payment for {fee.name}",
            status='pending',
        )

        # Try Flutterwave if key is configured
        if settings.FLUTTERWAVE_SECRET_KEY:
            link = _initiate_flutterwave(payment, request)
            if link:
                return redirect(link)

        messages.info(
            request,
            f"Payment {payment.receipt_id} created. "
            f"Complete payment via your mobile money menu."
        )
        return redirect('finance:payment_detail', pk=payment.pk)

    return render(request, 'finance/initiate.html', {'fees': fees})


def _initiate_flutterwave(payment, request):
    """Call Flutterwave API and return payment link or None."""
    try:
        resp = requests.post(
            "https://api.flutterwave.com/v3/payments",
            json={
                "tx_ref": payment.receipt_id,
                "amount": str(payment.amount),
                "currency": "XAF",
                "redirect_url": request.build_absolute_uri(
                    f"/finance/verify/{payment.receipt_id}/"
                ),
                "payment_options": "mobilemoneyfranco",
                "customer": {
                    "email": payment.user.email,
                    "phonenumber": payment.phone_number,
                    "name": payment.user.get_full_name(),
                },
                "customizations": {
                    "title": "SmartLearn Payment",
                    "description": payment.description,
                },
            },
            headers={
                "Authorization": f"Bearer {settings.FLUTTERWAVE_SECRET_KEY}",
                "Content-Type": "application/json",
            },
            timeout=15,
        )
        data = resp.json()
        if data.get('status') == 'success':
            payment.flutterwave_ref = data['data'].get('flw_ref', '')
            payment.save(update_fields=['flutterwave_ref'])
            return data['data'].get('link')
    except Exception:
        pass
    return None


@login_required
def verify_payment(request, receipt_id):
    payment = get_object_or_404(Payment, receipt_id=receipt_id, user=request.user)
    status = request.GET.get('status', '')

    if status == 'successful':
        payment.status = 'completed'
        payment.completed_at = timezone.now()
        payment.save()
        messages.success(request, f"Payment {receipt_id} verified! Thank you.")
    elif status == 'cancelled':
        payment.status = 'failed'
        payment.save()
        messages.error(request, "Payment was cancelled.")
    else:
        messages.warning(request, "Payment status unclear. Please contact support.")

    return redirect('finance:payment_detail', pk=payment.pk)


@login_required
def payment_detail(request, pk):
    payment = get_object_or_404(Payment, pk=pk)
    if not (request.user.is_staff or request.user.role == 'admin' or payment.user == request.user):
        messages.error(request, "Access denied.")
        return redirect('finance:payment_list')
    return render(request, 'finance/payment_detail.html', {'payment': payment})
