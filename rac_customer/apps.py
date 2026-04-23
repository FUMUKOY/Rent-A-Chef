from django.apps import AppConfig

class RacCustomerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'rac_customer'

    def ready(self):
        import rac_customer.hooks  # this code connects the IPN signal handlers paypal documantation
