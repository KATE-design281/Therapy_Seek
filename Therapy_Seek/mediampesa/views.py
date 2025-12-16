import os
import base64
import json
from datetime import datetime
import requests
from dotenv import load_dotenv
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.core.mail import send_mail
from .models import Transactions
from media_assets.models import MediaAsset

load_dotenv()

SHORTCODE = os.getenv('SHORTCODE')
PASSKEY = os.getenv('PASSKEY')
BASE_URL = os.getenv('BASE_URL')
CONSUMER_KEY = os.getenv('CONSUMER_KEY')
CONSUMER_SECRET = os.getenv('CONSUMER_SECRET')
CALLBACK_URL = os.getenv('CALLBACK_URL')


def generate_access_token():
    """Generate MPESA access token"""
    auth_url = f'{BASE_URL}/oauth/v1/generate?grant_type=client_credentials'
    response = requests.get(auth_url, auth=(CONSUMER_KEY, CONSUMER_SECRET))
    token = response.json().get('access_token')
    print("[ACCESS TOKEN] Generated:", token)
    return token


def index(request):
    """Display payment form / checkout page"""
    media = None
    media_id = request.GET.get('media_id')
    if media_id:
        media = MediaAsset.objects.filter(pk=media_id).first()
    return render(request, 'mediampesa/index.html', {'media': media})


@csrf_exempt
def stk_push(request):
    """Initiate STK push"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=400)

    phone = request.POST.get('phone')
    amount = request.POST.get('amount')
    name = request.POST.get('name')
    email = request.POST.get('email')
    media_id = request.POST.get('media_id')

    # Normalize phone number
    if phone.startswith('0'):
        phone = '254' + phone[1:]
    elif phone.startswith('+'):
        phone = phone.replace('+', '')

    try:
        amount = int(amount)
    except ValueError:
        return JsonResponse({'error': 'Invalid amount'}, status=400)

    # Create transaction record
    transaction = Transactions.objects.create(
        phone_number=phone,
        amount=amount,
        status='Pending',
        description=f"Awaiting status result (media_id={media_id})",
        name=name,
        email=email
    )

    access_token = generate_access_token()
    if not access_token:
        transaction.status = 'Failed'
        transaction.description = 'Failed to generate access token'
        transaction.save()
        return JsonResponse({'error': 'Failed to generate access token'}, status=500)

    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    password = base64.b64encode(f"{SHORTCODE}{PASSKEY}{timestamp}".encode()).decode()

    payload = {
        "BusinessShortCode": SHORTCODE,
        "Password": password,
        "Timestamp": timestamp,
        "TransactionType": "CustomerPayBillOnline",
        "Amount": amount,
        "PartyA": phone,
        "PartyB": SHORTCODE,
        "PhoneNumber": phone,
        "CallBackURL": f"{CALLBACK_URL.rstrip('/')}/mediampesa/callback/",
        "AccountReference": f"Transaction_{transaction.id}",
        "TransactionDesc": "Payment for Services"
    }

    stk_url = f"{BASE_URL}/mpesa/stkpush/v1/processrequest"
    headers = {"Authorization": f"Bearer {access_token}", "Content-Type": "application/json"}

    try:
        response = requests.post(stk_url, json=payload, headers=headers, timeout=30)
        response_data = response.json()
        print("[STK PUSH] Response:", json.dumps(response_data, indent=2))
    except Exception as e:
        transaction.status = 'Failed'
        transaction.description = str(e)
        transaction.save()
        return JsonResponse({'error': 'STK push request failed'}, status=500)

    checkout_request_id = response_data.get('CheckoutRequestID')
    if not checkout_request_id:
        transaction.status = 'Failed'
        transaction.description = response_data.get('errorMessage', 'No CheckoutRequestID returned')
        transaction.save()
        return JsonResponse({'error': 'STK push failed'}, status=500)

    transaction.transaction_id = checkout_request_id
    transaction.description = response_data.get('ResponseDescription', 'STK push initiated')
    transaction.save()

    return redirect('mediampesa:waiting_page', transaction_id=transaction.id)


def waiting_page(request, transaction_id):
    """Display waiting page"""
    transaction = get_object_or_404(Transactions, id=transaction_id)
    return render(request, 'mediampesa/waiting.html', {'transaction_id': transaction.id})


@csrf_exempt
def callback(request):
    """Handle MPESA callback"""
    if request.method != 'POST':
        return JsonResponse({'error': 'Invalid request method'}, status=400)

    try:
        data = json.loads(request.body)
        print("[CALLBACK] Received:", json.dumps(data, indent=2))

        stk_callback = data.get('Body', {}).get('stkCallback', {})
        checkout_request_id = stk_callback.get('CheckoutRequestID')
        result_code = stk_callback.get('ResultCode')
        result_desc = stk_callback.get('ResultDesc', 'No description')
        callback_metadata = stk_callback.get('CallbackMetadata', {}).get('Item', [])

        # Find transaction
        transaction = Transactions.objects.filter(transaction_id=checkout_request_id).first()
        if not transaction:
            # fallback: search by AccountReference in callback metadata
            account_ref_item = next((item.get('Value') for item in callback_metadata if item.get('Name') == 'AccountReference'), None)
            if account_ref_item:
                transaction = Transactions.objects.filter(description__icontains=account_ref_item).first()

        if not transaction:
            print(f"[CALLBACK] Transaction not found for CheckoutRequestID {checkout_request_id}")
            return JsonResponse({"error": "Transaction not found"}, status=404)

        # Store raw callback
        transaction.mpesa_callback_raw = data

        if result_code == 0:
            # Payment successful
            receipt_number = next((i.get('Value') for i in callback_metadata if i.get('Name') == 'MpesaReceiptNumber'), None)
            amount = next((i.get('Value') for i in callback_metadata if i.get('Name') == 'Amount'), None)
            transaction_date_str = next((i.get('Value') for i in callback_metadata if i.get('Name') == 'TransactionDate'), None)
            transaction_date = datetime.strptime(str(transaction_date_str), '%Y%m%d%H%M%S') if transaction_date_str else None

            transaction.mpesa_receipt_number = receipt_number
            transaction.amount = amount
            transaction.transaction_date = transaction_date
            transaction.status = 'Success'
            transaction.description = 'Payment Successful'
            transaction.save()
            print(f"[CALLBACK] Transaction {checkout_request_id} marked Success")

            # Send email receipt
            if transaction.email:
                subject = "Payment Receipt Confirmation"
                message = f"Dear {transaction.name},\n\nThank you for your payment of {transaction.amount}.\nYour receipt is {transaction.mpesa_receipt_number}."
                html_message = f"<p>Dear {transaction.name},</p><p>Thank you for your payment of {transaction.amount}</p><p>Receipt: {transaction.mpesa_receipt_number}</p>"
                send_mail(subject, message, 'noreply@therapyseek.com', [transaction.email], html_message=html_message, fail_silently=True)

        elif result_code == 1032:
            transaction.status = 'Cancelled'
            transaction.description = 'Transaction Cancelled by User'
            transaction.save()
            print(f"[CALLBACK] Transaction {checkout_request_id} Cancelled")
        else:
            transaction.status = 'Failed'
            transaction.description = result_desc
            transaction.save()
            print(f"[CALLBACK] Transaction {checkout_request_id} Failed: {result_desc}")

        return JsonResponse({"message": "Callback processed"}, status=200)

    except Exception as e:
        print(f"[CALLBACK] Error: {e}")
        return JsonResponse({"error": str(e)}, status=500)


def check_status(request, transaction_id):
    """Polling endpoint for waiting page"""
    transaction = Transactions.objects.filter(id=transaction_id).first()
    if not transaction:
        return JsonResponse({"status": "failed", "message": "Transaction not found"}, status=404)
    return JsonResponse({"status": transaction.status, "message": transaction.description}, status=200)


def payment_successful(request):
    return render(request, "mediampesa/payment_successful.html")


def payment_failed(request):
    return render(request, "mediampesa/payment_failed.html")


def payment_cancelled(request):
    return render(request, "mediampesa/payment_cancelled.html")

