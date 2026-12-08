from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings


def send_receipt_email(bill):
    """Send receipt email to customer when bill is paid"""
    order = bill.order
    customer = order.customer

    if not customer.email:
        return False

    # Build order items list
    items = []
    for item in order.items.select_related('menu_item'):
        items.append({
            'name': item.menu_item.name,
            'quantity': item.quantity,
            'price': item.price_at_order,
            'subtotal': item.subtotal,
        })

    # Build email body
    subject = f'🧾 Your Receipt from Swadishta Restaurant - Order #{order.id}'

    message = f"""
Dear {customer.first_name or customer.username},

Thank you for dining with us at Swadishta Restaurant! 🍽️

════════════════════════════════
        ORDER RECEIPT
════════════════════════════════
Order ID     : #{order.id}
Date         : {bill.paid_at.strftime('%d %b %Y, %I:%M %p') if bill.paid_at else 'N/A'}
════════════════════════════════

ITEMS ORDERED:
"""
    for item in items:
        message += f"""
  {item['name']}
  {item['quantity']} x ₹{item['price']} = ₹{item['subtotal']}
"""

    message += f"""
════════════════════════════════
Subtotal     : ₹{bill.total_amount}
GST (18%)    : ₹{bill.tax}
────────────────────────────────
GRAND TOTAL  : ₹{bill.grand_total}
════════════════════════════════

Payment Status : PAID ✅

We hope you enjoyed your meal!
Visit us again soon. 😊

Warm regards,
Swadishta Restaurant Team
"""

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[customer.email],
            fail_silently=False,
        )
        # Mark receipt as sent
        bill.receipt_sent = True
        bill.save()
        return True
    except Exception as e:
        print(f"Email failed: {e}")
        return False