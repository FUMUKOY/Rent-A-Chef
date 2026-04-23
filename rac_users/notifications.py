from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.conf import settings

def send_booking_email(booking, template_name, subject):
    """
    Generic email sender for booking notifications
    """
    customer_email = booking.customerid.user.email
    chef_email = booking.chefid.user.email
    
    context = {
        'booking': booking,
        'customer_name': booking.customerid.user.first_name,
        'chef_name': booking.chefid.user.first_name,
        'booking_date': booking.date,
        'booking_price': booking.price,
    }
    
    #email template content to be rendered here
    email_content = render_to_string(f'emails/{template_name}.txt', context)
    
    send_mail(
        subject,
        email_content,
        settings.DEFAULT_FROM_EMAIL,
        [customer_email, chef_email],
        fail_silently=False,
    )

def send_payment_success_email(booking):
    send_booking_email(
        booking,
        'payment_success',
        'Payment Successful - Booking Confirmed'
    )

def send_payment_cancelled_email(booking):
    send_booking_email(
        booking,
        'payment_cancelled',
        'Booking Payment Cancelled'
    )

def send_booking_rejected_email(booking):
    send_booking_email(
        booking,
        'booking_rejected',
        'Booking Request Rejected'
    )

def send_booking_accepted_email(booking):
    send_booking_email(
        booking,
        'booking_accepted',
        'Booking Request Accepted - Payment Required'
    )