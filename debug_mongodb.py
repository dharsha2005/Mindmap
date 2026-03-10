"""
Debug script to check MongoDB data and search functionality
"""

import os
from database.mongodb_connection import get_mongodb_connection
from database.mongodb_queries import CarMongoQueries

def debug_mongodb():
    """Debug MongoDB connection and data."""
    
    # Connect to MongoDB
    uri = "mongodb+srv://onlytamilan6_db_user:08-Aug-05@cluster0.irjjr71.mongodb.net/car_mindmap?retryWrites=true&w=majority&appName=Cluster0"
    db = get_mongodb_connection(uri, "car_mindmap")
    
    print("✅ MongoDB Connection Successful!")
    print(f"Database: {db.database_name}")
    
    # Check database info
    info = db.get_database_info()
    print(f"\n📊 Database Info:")
    print(f"Collections: {info['collections']}")
    
    # Check companies
    companies = db.find_documents('companies')
    print(f"\n🏢 Companies ({len(companies)}):")
    for company in companies:
        print(f"  - {company['name']} (ID: {company['_id']})")
    
    # Check cars
    cars = db.find_documents('cars')
    print(f"\n🚗 Cars ({len(cars)}):")
    for car in cars:
        print(f"  - {car['name']} {car['model']} (ID: {car['_id']}, Company: {car['company_id']})")
    
    # Test search functionality
    print(f"\n🔍 Testing search for 'Swift':")
    queries = CarMongoQueries(db)
    results = queries.find_car_by_name('Swift')
    print(f"Search results: {len(results)}")
    for result in results:
        print(f"  Found: {result}")
    
    # Test direct search with regex
    print(f"\n🔍 Testing direct regex search:")
    search_pipeline = [
        {
            '$match': {
                '$or': [
                    {'name': {'$regex': 'Swift', '$options': 'i'}},
                    {'model': {'$regex': 'Swift', '$options': 'i'}}
                ]
            }
        }
    ]
    direct_results = db.aggregate_documents('cars', search_pipeline)
    print(f"Direct search results: {len(direct_results)}")
    for result in direct_results:
        print(f"  Found: {result}")
    
    db.close_connection()

if __name__ == "__main__":
    debug_mongodb()
