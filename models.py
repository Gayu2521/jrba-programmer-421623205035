import math
import re


class InvalidStatusError(Exception):
    """Raised when an invalid parcel status transition is attempted."""
    pass


# AI-assisted (Gemini), checked by me
class Parcel:
    """Base class representing a parcel booking."""
    service = "base"

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or not re.fullmatch(r"VPS\d{4}", parcel_id):
            raise ValueError(f"Invalid parcel_id: {parcel_id}")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender cannot be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination cannot be empty")
        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError(f"Weight must be a number, got: {weight_kg}")
        if weight_kg <= 0 or weight_kg > 30:
            raise ValueError(f"Weight must be > 0 and <= 30 kg, got: {weight_kg}")

        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Return weight rounded UP to the next whole kg, minimum 1 kg."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Calculate delivery charge (overridden by subclasses)."""
        raise NotImplementedError("Subclasses must implement charge()")

    def advance(self):
        """Move parcel to the next delivery stage."""
        transitions = {
            "BOOKED": "IN_TRANSIT",
            "IN_TRANSIT": "OUT_FOR_DELIVERY",
            "OUT_FOR_DELIVERY": "DELIVERED",
        }
        if self.status not in transitions:
            raise InvalidStatusError(f"Cannot advance parcel from status {self.status}")
        self.status = transitions[self.status]
        self.history.append(self.status)

    def mark_returned(self):
        """Mark parcel as RETURNED if currently in transit or out for delivery."""
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(f"Cannot return parcel from status {self.status}")
        self.status = "RETURNED"
        self.history.append(self.status)

    def to_dict(self):
        """Return a dictionary representation of the parcel."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }

    def __repr__(self):
        return (
            f"{self.__class__.__name__}('{self.parcel_id}', "
            f"'{self.destination}', {self.weight_kg} kg, {self.status})"
        )


class StandardParcel(Parcel):
    """Standard parcel service: Rs 40 + Rs 20 per billable kg."""
    service = "standard"

    def charge(self):
        return 40 + 20 * self.billable_kg()


class ExpressParcel(Parcel):
    """Express parcel service: Rs 60 + Rs 30 per billable kg."""
    service = "express"

    def charge(self):
        return 60 + 30 * self.billable_kg()


class FragileParcel(StandardParcel):
    """Fragile parcel service: standard charge + Rs 25 handling."""
    service = "fragile"

    def charge(self):
        return super().charge() + 25


SERVICE_CLASSES = {
    "standard": StandardParcel,
    "express": ExpressParcel,
    "fragile": FragileParcel,
}


# AI-assisted (Gemini), checked by me
def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Instantiate the appropriate Parcel subclass for the given service name."""
    if not isinstance(service, str):
        raise ValueError(f"Unknown service: {service}")
    normalized = service.strip().lower()
    parcel_cls = SERVICE_CLASSES.get(normalized)
    if parcel_cls is None:
        raise ValueError(f"Unknown service: {service}")
    return parcel_cls(parcel_id, sender, destination, weight_kg)


# AI-assisted (Gemini), checked by me
class Hub:
    """Represents a courier hub storing parcels by parcel_id."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        return [p for p in self._parcels.values() if p.destination == destination]

    def count_by_status(self):
        counts = {}
        for p in self._parcels.values():
            counts[p.status] = counts.get(p.status, 0) + 1
        return counts

    def total_revenue(self):
        return sum(p.charge() for p in self._parcels.values() if p.status != "RETURNED")

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        return iter(self._parcels.values())
