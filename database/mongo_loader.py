"""
MongoDB Loader for CSV Car Dataset
Reads the cars.csv file and stores rows into a MongoDB collection.
"""

import csv
import re
import os
from typing import Dict, Any

from pymongo import MongoClient


def _normalize_field_name(name: str) -> str:
    """
    Convert CSV header to a Mongo-friendly, snake_case field name.
    """
    # Replace non-alphanumeric characters with underscores
    cleaned = re.sub(r"[^0-9a-zA-Z]+", "_", name).strip("_")
    return cleaned.lower()


def load_csv_to_mongo(
    csv_path: str = "cars.csv",
    mongo_uri: str = None,
    db_name: str = "car_mindmap",
    collection_name: str = "cars_raw",
    clear_collection: bool = True,
) -> int:
    """
    Load the cars CSV into a MongoDB collection.

    Args:
        csv_path: Path to the CSV file (relative to project root by default)
        mongo_uri: MongoDB connection URI
        db_name: Target database name
        collection_name: Target collection name
        clear_collection: If True, drop existing data before inserting

    Returns:
        Number of inserted documents.
    """
    # Prefer explicit URI, then env var, then local default
    if mongo_uri is None:
        mongo_uri = os.environ.get("MONGODB_URI", "mongodb://localhost:27017")

    client = MongoClient(mongo_uri)
    db = client[db_name]
    collection = db[collection_name]

    if clear_collection:
        collection.drop()

    inserted = 0

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        # Build a mapping from original header -> normalized field name
        header_map: Dict[str, str] = {
            original: _normalize_field_name(original) for original in reader.fieldnames or []
        }

        docs = []
        for row in reader:
            doc: Dict[str, Any] = {}
            for original_key, value in row.items():
                if original_key not in header_map:
                    continue
                key = header_map[original_key]
                # Trim whitespace and convert empty strings to None
                if isinstance(value, str):
                    value = value.strip()
                    if value == "":
                        value = None
                doc[key] = value

            # Add a simple composite identifier for convenience
            make = doc.get("make")
            model = doc.get("model")
            variant = doc.get("variant")
            if make and model:
                doc["car_key"] = f"{make} {model}".strip()
            if make and model and variant:
                doc["car_variant_key"] = f"{make} {model} {variant}".strip()

            docs.append(doc)

    if docs:
        result = collection.insert_many(docs)
        inserted = len(result.inserted_ids)

    return inserted


if __name__ == "__main__":
    count = load_csv_to_mongo()
    print(f"Inserted {count} documents into MongoDB (database='car_mindmap', collection='cars_raw').")

