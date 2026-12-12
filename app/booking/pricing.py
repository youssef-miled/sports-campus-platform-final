from abc import ABC, abstractmethod
from datetime import time

PEAK_START = time(17, 0)
PEAK_END = time(22, 0)


def base_price(court, slot):
    return court.price_per_hour * slot.duration_minutes / 60


class PricingStrategy(ABC):
    @abstractmethod
    def compute_price(self, court, slot):
        pass


class PeakPricing(PricingStrategy):
    label = "Peak hours"

    def compute_price(self, court, slot):
        return base_price(court, slot) * 1.25


class OffPeakPricing(PricingStrategy):
    label = "Off-peak"

    def compute_price(self, court, slot):
        return base_price(court, slot) * 0.85


def strategy_for(slot):
    if PEAK_START <= slot.start_time < PEAK_END:
        return PeakPricing()
    return OffPeakPricing()