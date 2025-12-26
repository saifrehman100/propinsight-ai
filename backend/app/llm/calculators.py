"""Financial calculators for property analysis."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


class PropertyCalculators:
    """Financial calculators for property analysis."""

    @staticmethod
    def calculate_monthly_mortgage(
        price: float,
        down_payment_pct: float = 20.0,
        interest_rate: float = 6.5,
        years: int = 30
    ) -> float:
        """Calculate monthly mortgage payment."""
        try:
            principal = price * (1 - down_payment_pct / 100)
            monthly_rate = interest_rate / 100 / 12
            num_payments = years * 12

            if monthly_rate == 0:
                return principal / num_payments

            monthly_payment = principal * (
                monthly_rate * (1 + monthly_rate) ** num_payments
            ) / ((1 + monthly_rate) ** num_payments - 1)

            return round(monthly_payment, 2)
        except Exception as e:
            logger.error(f"Error calculating mortgage: {e}")
            return 0.0

    @staticmethod
    def calculate_total_monthly_cost(
        price: float,
        property_tax_annual: Optional[float] = None,
        hoa_monthly: Optional[float] = None,
        insurance_annual: Optional[float] = None,
        down_payment_pct: float = 20.0,
        interest_rate: float = 6.5
    ) -> dict:
        """Calculate total monthly housing cost."""
        mortgage = PropertyCalculators.calculate_monthly_mortgage(
            price, down_payment_pct, interest_rate
        )

        # Estimate if not provided
        tax_monthly = (property_tax_annual or price * 0.012) / 12
        hoa = hoa_monthly or 0
        insurance_monthly = (insurance_annual or price * 0.005) / 12

        return {
            'mortgage': mortgage,
            'property_tax': round(tax_monthly, 2),
            'hoa': round(hoa, 2),
            'insurance': round(insurance_monthly, 2),
            'total': round(mortgage + tax_monthly + hoa + insurance_monthly, 2)
        }

    @staticmethod
    def calculate_price_per_sqft(price: float, sqft: int) -> float:
        """Calculate price per square foot."""
        if sqft <= 0:
            return 0.0
        return round(price / sqft, 2)

    @staticmethod
    def calculate_cap_rate(
        annual_income: float,
        property_value: float,
        annual_expenses: float = 0
    ) -> float:
        """Calculate capitalization rate for investment properties."""
        if property_value <= 0:
            return 0.0

        noi = annual_income - annual_expenses
        cap_rate = (noi / property_value) * 100
        return round(cap_rate, 2)

    @staticmethod
    def estimate_closing_costs(price: float) -> dict:
        """Estimate closing costs."""
        return {
            'origination_fee': round(price * 0.01, 2),
            'appraisal': 500,
            'inspection': 400,
            'title_insurance': round(price * 0.005, 2),
            'recording_fees': 200,
            'estimated_total': round(price * 0.025, 2)
        }


calculators = PropertyCalculators()
