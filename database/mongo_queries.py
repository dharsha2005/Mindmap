"""
MongoDB-backed query executor for car mind maps.

This adapter reads from the cars_raw collection (loaded from cars.csv)
and exposes a QueryExecutor-like interface so existing GraphBuilder
and visualization code can work without changes.
"""

from typing import Any, Dict, List, Optional
import os

from pymongo import MongoClient

class MongoQueryExecutor:
    """
    Minimal QueryExecutor-style wrapper around a MongoDB collection.

    It maps Mongo documents into the same logical structure expected
    by GraphBuilder:
      - car: core car info + company name
      - features: list of name/value feature dictionaries
      - specifications: list of name/value/unit spec dictionaries
      - related_cars: other cars from same make
    """

    def __init__(
        self,
        mongo_uri: str = None,
        db_name: str = "car_mindmap",
        collection_name: str = "cars_raw",
    ):
        # Prefer explicit URI, then env var, then local default
        if mongo_uri is None:
            mongo_uri = os.environ.get("MONGODB_URI", "mongodb://localhost:27017")

        self.client = MongoClient(mongo_uri)
        self.db = self.client[db_name]
        self.collection = self.db[collection_name]

    # ---------- Core helpers ----------

    def _build_car_dict(self, doc: Dict[str, Any]) -> Dict[str, Any]:
        """Convert a Mongo document into a car dict compatible with GraphBuilder."""
        ex_showroom = doc.get("ex_showroom_price")
        price_num: Optional[float] = None
        if isinstance(ex_showroom, str):
            # Strip currency and commas, try to parse
            digits = "".join(ch for ch in ex_showroom if ch.isdigit())
            if digits:
                try:
                    price_num = float(digits)
                except ValueError:
                    price_num = None

        car = {
            "id": str(doc.get("_id")),
            "name": doc.get("model") or doc.get("make") or "Unknown",
            "model": doc.get("variant") or "",
            "year": "",  # CSV does not include model year
            "price": price_num,
            "company_id": doc.get("make") or "",
            "company_name": doc.get("make") or "",
            "country": "",
        }
        return car

    def _build_features(self, doc: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Derive a set of "features" from the flat CSV fields.
        These are treated as descriptive attributes (non-numeric or categorical).
        """
        features: List[Dict[str, Any]] = []
        feature_fields = [
            ("Fuel Type", "fuel_type"),
            ("Body Type", "body_type"),
            ("Seats", "seating_capacity"),
            ("Power Steering", "power_steering"),
            ("Power Windows", "power_windows"),
            ("Transmission", "type"),
            ("Drivetrain", "drivetrain"),
            ("Emission Norm", "emission_norm"),
            ("Fuel System", "fuel_system"),
        ]

        fid = 1
        for name, field in feature_fields:
            value = doc.get(field)
            if value:
                features.append(
                    {
                        "id": fid,
                        "name": name,
                        "description": "",
                        "value": value,
                    }
                )
                fid += 1

        return features

    def _build_specifications(self, doc: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Derive "specifications" (usually numeric/measurement-like fields).
        """
        specs: List[Dict[str, Any]] = []
        spec_fields = [
            ("Displacement", "displacement", "cc"),
            ("Cylinders", "cylinders", ""),
            ("City Mileage", "city_mileage", "km/l"),
            ("Highway Mileage", "highway_mileage", "km/l"),
            ("ARAI Mileage", "arai_certified_mileage", "km/l"),
            ("Fuel Tank Capacity", "fuel_tank_capacity", "litres"),
            ("Length", "length", "mm"),
            ("Width", "width", "mm"),
            ("Height", "height", "mm"),
            ("Ground Clearance", "ground_clearance", "mm"),
            ("Boot Space", "boot_space", "litres"),
            ("Power", "power", ""),
            ("Torque", "torque", ""),
        ]

        sid = 1
        for name, field, unit in spec_fields:
            value = doc.get(field)
            if value:
                specs.append(
                    {
                        "id": sid,
                        "name": name,
                        "unit": unit,
                        "value": value,
                    }
                )
                sid += 1

        return specs

    def _find_related_cars(self, make: str, current_id: str) -> List[Dict[str, Any]]:
        """
        Find other cars from the same manufacturer.
        """
        if not make:
            return []

        cursor = (
            self.collection.find({"make": make, "_id": {"$ne": current_id}})
            .limit(6)
        )
        related: List[Dict[str, Any]] = []
        for doc in cursor:
            related.append(self._build_car_dict(doc))
        return related

    # ---------- Public API used by app & web ----------

    def find_car_by_name(self, car_name: str) -> List[Dict[str, Any]]:
        """
        Approximate search by model or make name (case-insensitive).
        """
        regex = {"$regex": car_name, "$options": "i"}
        cursor = self.collection.find(
            {"$or": [{"model": regex}, {"make": regex}, {"car_key": regex}]}
        ).limit(20)

        results: List[Dict[str, Any]] = []
        for doc in cursor:
            results.append(self._build_car_dict(doc))
        return results

    def get_complete_car_data(self, car_name: str) -> Dict[str, Any]:
        """
        Return a structure compatible with QueryExecutor.get_complete_car_data.
        """
        # Try to find closest match by model first
        regex = {"$regex": car_name, "$options": "i"}
        doc = self.collection.find_one(
            {"$or": [{"model": regex}, {"car_key": regex}, {"make": regex}]}
        )
        if not doc:
            return {}

        car = self._build_car_dict(doc)
        features = self._build_features(doc)
        specifications = self._build_specifications(doc)
        related_cars = self._find_related_cars(car.get("company_name", ""), doc["_id"])

        return {
            "car": car,
            "features": features,
            "specifications": specifications,
            "company_cars": related_cars,
            "related_cars": related_cars,
        }

    def search_by_feature(self, feature_name: str) -> List[Dict[str, Any]]:
        """
        Very simple feature search across a few key boolean/text fields.
        """
        regex = {"$regex": feature_name, "$options": "i"}
        cursor = self.collection.find(
            {
                "$or": [
                    {"audiosystem": regex},
                    {"seats_material": regex},
                    {"ventilation_system": regex},
                    {"power_steering": regex},
                    {"power_windows": regex},
                ]
            }
        ).limit(20)

        results: List[Dict[str, Any]] = []
        for doc in cursor:
            results.append(self._build_car_dict(doc))
        return results

    def search_by_specification(self, spec_name: str) -> List[Dict[str, Any]]:
        """
        Simple spec search based on spec field names.
        """
        spec_name_lower = spec_name.lower()
        # Map a few friendly names to actual fields
        field_candidates: List[str] = []
        if "mileage" in spec_name_lower:
            field_candidates.extend(
                ["city_mileage", "highway_mileage", "arai_certified_mileage"]
            )
        if "engine" in spec_name_lower or "cc" in spec_name_lower:
            field_candidates.append("displacement")
        if "power" in spec_name_lower:
            field_candidates.append("power")
        if "torque" in spec_name_lower:
            field_candidates.append("torque")
        if "length" in spec_name_lower:
            field_candidates.append("length")
        if "width" in spec_name_lower:
            field_candidates.append("width")
        if "height" in spec_name_lower:
            field_candidates.append("height")

        mongo_filter: Dict[str, Any] = {}
        if field_candidates:
            # Require that at least one of these fields exists
            mongo_filter["$or"] = [{field: {"$ne": None}} for field in field_candidates]

        cursor = self.collection.find(mongo_filter or {}).limit(20)
        results: List[Dict[str, Any]] = []
        for doc in cursor:
            results.append(self._build_car_dict(doc))
        return results

