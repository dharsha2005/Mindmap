"""
Helper script to load the provided cars.csv dataset into MongoDB.

Usage:
    1. Make sure MongoDB is running locally on mongodb://localhost:27017
    2. Install requirements:  pip install -r requirements.txt
    3. Run:
           python load_to_mongo.py
       or:
           python load_to_mongo.py --csv cars.csv --db car_mindmap --collection cars_raw
"""

import argparse
import os

from database.mongo_loader import load_csv_to_mongo


def main() -> None:
    parser = argparse.ArgumentParser(description="Load cars.csv into MongoDB")
    parser.add_argument(
        "--csv",
        type=str,
        default="cars.csv",
        help="Path to the cars CSV file (default: cars.csv in project root)",
    )
    parser.add_argument(
        "--mongo-uri",
        type=str,
        default="mongodb://localhost:27017",
        help="MongoDB URI (default: mongodb://localhost:27017)",
    )
    parser.add_argument(
        "--db",
        type=str,
        default="car_mindmap",
        help="MongoDB database name (default: car_mindmap)",
    )
    parser.add_argument(
        "--collection",
        type=str,
        default="cars_raw",
        help="MongoDB collection name (default: cars_raw)",
    )
    parser.add_argument(
        "--append",
        action="store_true",
        help="Append to existing collection instead of clearing it first",
    )

    args = parser.parse_args()

    csv_path = args.csv
    if not os.path.isabs(csv_path):
        csv_path = os.path.join(os.path.dirname(__file__), csv_path)

    inserted = load_csv_to_mongo(
        csv_path=csv_path,
        mongo_uri=args.mongo_uri,
        db_name=args.db,
        collection_name=args.collection,
        clear_collection=not args.append,
    )

    print(
        f"Inserted {inserted} documents into MongoDB "
        f"(database='{args.db}', collection='{args.collection}')."
    )


if __name__ == "__main__":
    main()

