"""OOP Domain Models and DeliveryPartner Class Hierarchy."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


def compute_bonus(on_time_percentage: float) -> float:
    """Calculate performance bonus based on on-time delivery percentage.

    Bonus Policy:
    - >= 95.0%: INR 2,000
    - 90.0% - 94.99%: INR 1,000
    - 80.0% - 89.99%: INR 500
    - < 80.0%: INR 0
    """
    if on_time_percentage >= 95.0:
        return 2000.0
    if on_time_percentage >= 90.0:
        return 1000.0
    if on_time_percentage >= 80.0:
        return 500.0
    return 0.0


@dataclass
class DeliveryPartner(ABC):
    """Abstract Base Class for MealMate delivery partners."""

    partner_id: int
    name: str
    phone: str
    vehicle_number: str
    base_salary: float = 0.0

    @abstractmethod
    def calculate_payout(self, total_deliveries: int, on_time_percentage: float) -> dict:
        """Calculate monthly payout breakdown for a delivery partner."""


@dataclass
class FullTimePartner(DeliveryPartner):
    """Full-time delivery partner: fixed monthly salary + per-delivery incentive + bonus."""

    per_delivery_incentive: float = 15.0

    def calculate_payout(self, total_deliveries: int, on_time_percentage: float) -> dict:
        """Override payout calculation for full-time partners."""
        base = self.base_salary if self.base_salary > 0 else 15000.0
        delivery_earnings = total_deliveries * self.per_delivery_incentive
        bonus = compute_bonus(on_time_percentage)
        total = round(base + delivery_earnings + bonus, 2)
        return {
            "partner_id": self.partner_id,
            "name": self.name,
            "partner_type": "full_time",
            "base_pay": round(base + delivery_earnings, 2),
            "bonus_amount": bonus,
            "total_payout": total,
        }


@dataclass
class PartTimePartner(DeliveryPartner):
    """Part-time delivery partner: per-delivery rate + performance bonus."""

    per_delivery_rate: float = 55.0

    def calculate_payout(self, total_deliveries: int, on_time_percentage: float) -> dict:
        """Override payout calculation for part-time partners."""
        base = round(total_deliveries * self.per_delivery_rate, 2)
        bonus = compute_bonus(on_time_percentage)
        total = round(base + bonus, 2)
        return {
            "partner_id": self.partner_id,
            "name": self.name,
            "partner_type": "part_time",
            "base_pay": base,
            "bonus_amount": bonus,
            "total_payout": total,
        }


def create_partner_instance(row: dict) -> DeliveryPartner:
    """Factory function to instantiate FullTimePartner or PartTimePartner from a DB row."""
    ptype = row["partner_type"]
    common = {
        "partner_id": row["partner_id"],
        "name": row["name"],
        "phone": row["phone"],
        "vehicle_number": row["vehicle_number"],
        "base_salary": float(row["base_salary"]),
    }
    if ptype == "full_time":
        return FullTimePartner(**common)
    if ptype == "part_time":
        return PartTimePartner(**common)
    raise ValueError(f"Unsupported partner_type: {ptype}")
