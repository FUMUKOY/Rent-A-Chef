from paypal.standard.models import ST_PP_COMPLETED
from paypal.standard.ipn.signals import valid_ipn_received
from django.dispatch import receiver
from django.conf import settings
from rac_customer import models
from rac_home.models import Bookings


@receiver(valid_ipn_received)
def paypal_payment_received(sender, **kwargs):
    ipn = sender
    if ipn.payment_status == ST_PP_COMPLETED:
        if ipn.receiver_email != settings.PAYPAL_RECEIVER_EMAIL:
            return  # Not a valid payment

        try:
            booking = Bookings.objects.get(bookingid=ipn.custom)
        except Bookings.DoesNotExist:
            return  # Booking not found

        if ipn.mc_gross == booking.converted_price_usd and ipn.mc_currency == 'USD':
            booking.status = 'Confirmed'
            booking.save()
            # Send confirmation emails to customer and chef
        else:
            booking.status = 'Error'
            booking.save()
