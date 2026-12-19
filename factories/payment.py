from typing import Any

from factories.abstraction import IFactory
from utilities.payments import IPaymentGatewayUtility, RazorpayGatewayUtility, StripeGatewayUtility


class PaymentFactory(IFactory[IPaymentGatewayUtility]):
    def registry(self) -> dict[str, type[Any]]:
        return {
            "razorpay": RazorpayGatewayUtility,
            "stripe": StripeGatewayUtility,
        }
