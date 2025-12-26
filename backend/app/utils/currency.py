"""Currency conversion utilities."""

import logging
from app.models.common import Currency

logger = logging.getLogger(__name__)

# Static exchange rates (in production, use live API)
EXCHANGE_RATES = {
    (Currency.USD, Currency.CAD): 1.35,
    (Currency.CAD, Currency.USD): 0.74,
}


class CurrencyConverter:
    """Currency conversion utility."""

    @staticmethod
    def convert(
        amount: float,
        from_currency: Currency,
        to_currency: Currency
    ) -> float:
        """Convert amount between currencies."""
        if from_currency == to_currency:
            return amount

        rate = EXCHANGE_RATES.get((from_currency, to_currency))
        if rate:
            return round(amount * rate, 2)

        logger.warning(f"No exchange rate for {from_currency} to {to_currency}")
        return amount

    @staticmethod
    def format_price(amount: float, currency: Currency) -> str:
        """Format price with currency symbol."""
        symbol = '$'  # Both USD and CAD use $
        return f"{symbol}{amount:,.0f} {currency.value}"


currency_converter = CurrencyConverter()
