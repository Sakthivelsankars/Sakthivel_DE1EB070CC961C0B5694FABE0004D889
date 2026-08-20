"""Prototype domain model for an eco reuse marketplace college project.

The module sketches the core workflows proposed for a platform that combines:
- second-hand product resale with expert review and approval
- rentals for e-scooters/EVs, cameras, and drones
- waste vendor discovery and recycling reward points

It is intentionally framework-free so the business rules can be tested before the
team builds the web UI in WordPress, Django, Flask, or another stack.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class Role(Enum):
    USER = "user"
    ADMIN = "admin"
    EXPERT = "human_expert"


class ProductCategory(Enum):
    MOBILE = "Mobile"
    TV = "TV"
    REFRIGERATOR = "Refrigerator"
    WASHING_MACHINE = "Washing Machine"
    LAPTOP = "Laptop"
    DESKTOP = "Desktop"


class ListingStatus(Enum):
    SUBMITTED = "submitted"
    EXPERT_REVIEW = "expert_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    PAID = "paid"


class RentalType(Enum):
    E_SCOOTER = "E-Scooter"
    CAMERA = "Camera"
    DRONE = "Drone"


@dataclass(frozen=True)
class User:
    user_id: int
    name: str
    role: Role
    aadhaar_verified: bool = False
    driving_license_verified: bool = False


@dataclass
class UsedProductListing:
    listing_id: int
    owner: User
    category: ProductCategory
    title: str
    expected_rate: float
    expert_review: str = ""
    approved_amount: float = 0.0
    status: ListingStatus = ListingStatus.SUBMITTED

    def send_to_expert(self) -> None:
        if self.status != ListingStatus.SUBMITTED:
            raise ValueError("Only submitted listings can be sent for expert review.")
        self.status = ListingStatus.EXPERT_REVIEW

    def approve(self, review: str, approved_amount: float) -> None:
        if self.status != ListingStatus.EXPERT_REVIEW:
            raise ValueError("Listing must be under expert review before approval.")
        if approved_amount <= 0:
            raise ValueError("Approved amount must be positive.")
        self.expert_review = review
        self.approved_amount = approved_amount
        self.status = ListingStatus.APPROVED

    def transfer_amount(self) -> str:
        if self.status != ListingStatus.APPROVED:
            raise ValueError("Only approved listings can receive amount transfer.")
        self.status = ListingStatus.PAID
        return f"Transferred ₹{self.approved_amount:.2f} to {self.owner.name}."


@dataclass(frozen=True)
class RentalAsset:
    asset_id: int
    rental_type: RentalType
    model: str
    hourly_rate: float
    deposit: float
    requires_driving_license: bool = False
    requires_operator_id: bool = False

    def can_be_rented_by(self, user: User) -> bool:
        if not user.aadhaar_verified:
            return False
        if self.requires_driving_license and not user.driving_license_verified:
            return False
        return True


@dataclass(frozen=True)
class WasteVendor:
    name: str
    zip_code: str
    accepted_materials: List[str]
    verified: bool = True


@dataclass
class RewardLedger:
    points_by_user: Dict[int, int] = field(default_factory=dict)

    def add_recycling_entry(self, user: User, kilograms: float) -> int:
        if kilograms <= 0:
            raise ValueError("Recycled kilograms must be positive.")
        earned_points = int(kilograms * 10)
        self.points_by_user[user.user_id] = self.points_by_user.get(user.user_id, 0) + earned_points
        return earned_points


def find_vendors_by_zip(vendors: List[WasteVendor], zip_code: str) -> List[WasteVendor]:
    return [vendor for vendor in vendors if vendor.verified and vendor.zip_code == zip_code]


def demo() -> None:
    user = User(1, "Sakthivel", Role.USER, aadhaar_verified=True, driving_license_verified=True)
    listing = UsedProductListing(101, user, ProductCategory.LAPTOP, "Dell used laptop", 18000)
    listing.send_to_expert()
    listing.approve("Good condition, battery needs replacement soon.", 14500)
    print(listing.transfer_amount())

    scooter = RentalAsset(201, RentalType.E_SCOOTER, "Low-speed city EV", 80, 1000)
    print(f"Rental allowed: {scooter.can_be_rented_by(user)}")

    vendors = [WasteVendor("Pillaiyarpalayam Green Collectors", "631501", ["plastic", "paper", "metal"])]
    print(find_vendors_by_zip(vendors, "631501"))

    ledger = RewardLedger()
    print(f"Reward points earned: {ledger.add_recycling_entry(user, 4.5)}")


if __name__ == "__main__":
    demo()
