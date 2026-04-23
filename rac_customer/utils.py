import requests
from decimal import Decimal
from django.conf import settings
from django.core.cache import cache

class CurrencyConverter:
    def __init__(self):
        self.api_key = settings.EXCHANGE_RATE_API_KEY 
        self.base_url = "https://api.exchangerate-api.com/v4/latest/ZAR"
        self.cache_key = "exchange_rate_zar_usd"
        self.cache_time = 3600  # Cache for 1 hour

    def get_exchange_rate(self):
        # Try to get rate from cache first
        rate = cache.get(self.cache_key)
        if rate is not None:
            return Decimal(str(rate))

        try:
            # Make API request if not in cache
            response = requests.get(self.base_url)
            response.raise_for_status()
            data = response.json()
            rate = Decimal(str(data['rates']['USD']))
            
            # Cache the new rate
            cache.set(self.cache_key, str(rate), self.cache_time)
            return rate
        except Exception as e:
            # Fallback rate in case of API failure (1 USD = ~18.5 ZAR as of March 2024)
            fallback_rate = Decimal('0.054')  # Approximately 1/18.5
            return fallback_rate

    def convert_to_usd(self, zar_amount):
        rate = self.get_exchange_rate()
        usd_amount = Decimal(str(zar_amount)) * rate
        # Round to 2 decimal places
        return round(usd_amount, 2)