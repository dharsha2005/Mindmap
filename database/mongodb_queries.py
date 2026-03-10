"""
MongoDB Queries Module
Contains MongoDB queries for car-related database operations.
"""

from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)


class CarMongoQueries:
    """Contains MongoDB queries for car-related database operations."""
    
    def __init__(self, db_connection):
        """
        Initialize MongoDB query executor.
        
        Args:
            db_connection: MongoDBConnection instance
        """
        self.db = db_connection
    
    def find_car_by_name(self, car_name: str) -> List[Dict[str, Any]]:
        """
        Find cars by name or model (partial match).
        
        Args:
            car_name: Car name or model to search for
            
        Returns:
            List of car dictionaries with company information
        """
        try:
            # Create case-insensitive regex search
            search_pattern = {'$regex': car_name, '$options': 'i'}
            
            pipeline = [
                {
                    '$match': {
                        '$or': [
                            {'name': search_pattern},
                            {'model': search_pattern}
                        ]
                    }
                },
                {
                    '$lookup': {
                        'from': 'companies',
                        'localField': 'company_id',
                        'foreignField': '_id',
                        'as': 'company'
                    }
                },
                {
                    '$unwind': '$company'
                },
                {
                    '$project': {
                        '_id': 1,
                        'name': 1,
                        'model': 1,
                        'year': 1,
                        'price': 1,
                        'company_id': '$company._id',
                        'company_name': '$company.name',
                        'country': '$company.country'
                    }
                }
            ]
            
            results = self.db.aggregate_documents('cars', pipeline)
            logger.info(f"Found {len(results)} cars matching '{car_name}'")
            return results
            
        except Exception as e:
            logger.error(f"Error finding car by name '{car_name}': {e}")
            raise
    
    def get_car_details(self, car_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about a specific car.
        
        Args:
            car_id: Car ID
            
        Returns:
            Car dictionary with company information or None if not found
        """
        try:
            pipeline = [
                {
                    '$match': {'_id': car_id}
                },
                {
                    '$lookup': {
                        'from': 'companies',
                        'localField': 'company_id',
                        'foreignField': '_id',
                        'as': 'company'
                    }
                },
                {
                    '$unwind': '$company'
                },
                {
                    '$project': {
                        '_id': 1,
                        'name': 1,
                        'model': 1,
                        'year': 1,
                        'price': 1,
                        'company_id': '$company._id',
                        'company_name': '$company.name',
                        'country': '$company.country'
                    }
                }
            ]
            
            results = self.db.aggregate_documents('cars', pipeline)
            return results[0] if results else None
            
        except Exception as e:
            logger.error(f"Error getting car details for ID {car_id}: {e}")
            raise
    
    def get_car_features(self, car_id: str) -> List[Dict[str, Any]]:
        """
        Get all features for a specific car.
        
        Args:
            car_id: Car ID
            
        Returns:
            List of feature dictionaries
        """
        try:
            pipeline = [
                {
                    '$match': {'car_id': car_id}
                },
                {
                    '$lookup': {
                        'from': 'features',
                        'localField': 'feature_id',
                        'foreignField': '_id',
                        'as': 'feature'
                    }
                },
                {
                    '$unwind': '$feature'
                },
                {
                    '$project': {
                        '_id': '$feature._id',
                        'name': '$feature.name',
                        'description': '$feature.description',
                        'value': 1
                    }
                }
            ]
            
            results = self.db.aggregate_documents('car_features', pipeline)
            logger.debug(f"Found {len(results)} features for car ID {car_id}")
            return results
            
        except Exception as e:
            logger.error(f"Error getting car features for ID {car_id}: {e}")
            raise
    
    def get_car_specifications(self, car_id: str) -> List[Dict[str, Any]]:
        """
        Get all specifications for a specific car.
        
        Args:
            car_id: Car ID
            
        Returns:
            List of specification dictionaries
        """
        try:
            pipeline = [
                {
                    '$match': {'car_id': car_id}
                },
                {
                    '$lookup': {
                        'from': 'specifications',
                        'localField': 'specification_id',
                        'foreignField': '_id',
                        'as': 'specification'
                    }
                },
                {
                    '$unwind': '$specification'
                },
                {
                    '$project': {
                        '_id': '$specification._id',
                        'name': '$specification.name',
                        'unit': '$specification.unit',
                        'value': 1
                    }
                }
            ]
            
            results = self.db.aggregate_documents('car_specifications', pipeline)
            logger.debug(f"Found {len(results)} specifications for car ID {car_id}")
            return results
            
        except Exception as e:
            logger.error(f"Error getting car specifications for ID {car_id}: {e}")
            raise
    
    def get_company_cars(self, company_id: str) -> List[Dict[str, Any]]:
        """
        Get all cars for a specific company.
        
        Args:
            company_id: Company ID
            
        Returns:
            List of car dictionaries
        """
        try:
            query = {'company_id': company_id}
            projection = {
                '_id': 1,
                'name': 1,
                'model': 1,
                'year': 1,
                'price': 1
            }
            
            results = self.db.find_documents('cars', query, projection)
            logger.debug(f"Found {len(results)} cars for company ID {company_id}")
            return results
            
        except Exception as e:
            logger.error(f"Error getting company cars for ID {company_id}: {e}")
            raise
    
    def search_by_feature(self, feature_name: str) -> List[Dict[str, Any]]:
        """
        Search for cars by feature name.
        
        Args:
            feature_name: Feature name to search for
            
        Returns:
            List of car dictionaries with company information
        """
        try:
            search_pattern = {'$regex': feature_name, '$options': 'i'}
            
            pipeline = [
                {
                    '$match': {
                        'name': search_pattern
                    }
                },
                {
                    '$lookup': {
                        'from': 'car_features',
                        'localField': '_id',
                        'foreignField': 'feature_id',
                        'as': 'car_features'
                    }
                },
                {
                    '$unwind': '$car_features'
                },
                {
                    '$lookup': {
                        'from': 'cars',
                        'localField': 'car_features.car_id',
                        'foreignField': '_id',
                        'as': 'car'
                    }
                },
                {
                    '$unwind': '$car'
                },
                {
                    '$lookup': {
                        'from': 'companies',
                        'localField': 'car.company_id',
                        'foreignField': '_id',
                        'as': 'company'
                    }
                },
                {
                    '$unwind': '$company'
                },
                {
                    '$project': {
                        '_id': '$car._id',
                        'name': '$car.name',
                        'model': '$car.model',
                        'year': '$car.year',
                        'price': '$car.price',
                        'company_name': '$company.name'
                    }
                }
            ]
            
            results = self.db.aggregate_documents('features', pipeline)
            logger.info(f"Found {len(results)} cars with feature '{feature_name}'")
            return results
            
        except Exception as e:
            logger.error(f"Error searching by feature '{feature_name}': {e}")
            raise
    
    def search_by_specification(self, spec_name: str) -> List[Dict[str, Any]]:
        """
        Search for cars by specification name.
        
        Args:
            spec_name: Specification name to search for
            
        Returns:
            List of car dictionaries with company information
        """
        try:
            search_pattern = {'$regex': spec_name, '$options': 'i'}
            
            pipeline = [
                {
                    '$match': {
                        'name': search_pattern
                    }
                },
                {
                    '$lookup': {
                        'from': 'car_specifications',
                        'localField': '_id',
                        'foreignField': 'specification_id',
                        'as': 'car_specs'
                    }
                },
                {
                    '$unwind': '$car_specs'
                },
                {
                    '$lookup': {
                        'from': 'cars',
                        'localField': 'car_specs.car_id',
                        'foreignField': '_id',
                        'as': 'car'
                    }
                },
                {
                    '$unwind': '$car'
                },
                {
                    '$lookup': {
                        'from': 'companies',
                        'localField': 'car.company_id',
                        'foreignField': '_id',
                        'as': 'company'
                    }
                },
                {
                    '$unwind': '$company'
                },
                {
                    '$project': {
                        '_id': '$car._id',
                        'name': '$car.name',
                        'model': '$car.model',
                        'year': '$car.year',
                        'price': '$car.price',
                        'company_name': '$company.name'
                    }
                }
            ]
            
            results = self.db.aggregate_documents('specifications', pipeline)
            logger.info(f"Found {len(results)} cars with specification '{spec_name}'")
            return results
            
        except Exception as e:
            logger.error(f"Error searching by specification '{spec_name}': {e}")
            raise
    
    def get_all_companies(self) -> List[Dict[str, Any]]:
        """
        Get all companies in the database.
        
        Returns:
            List of company dictionaries
        """
        try:
            projection = {
                '_id': 1,
                'name': 1,
                'country': 1,
                'founded_year': 1
            }
            
            results = self.db.find_documents('companies', projection)
            logger.debug(f"Retrieved {len(results)} companies")
            return results
            
        except Exception as e:
            logger.error(f"Error getting all companies: {e}")
            raise
    
    def get_complete_car_data(self, car_name: str) -> Dict[str, Any]:
        """
        Get complete data for a car including features and specifications.
        
        Args:
            car_name: Car name to search for
            
        Returns:
            Dictionary containing complete car data
        """
        cars = self.find_car_by_name(car_name)
        if not cars:
            return {}
        
        # Use the first matching car
        car = cars[0]
        car_id = car['_id']
        
        # Get related data
        features = self.get_car_features(car_id)
        specifications = self.get_car_specifications(car_id)
        company_cars = self.get_company_cars(car['company_id'])
        
        # Build complete data structure
        complete_data = {
            'car': car,
            'features': features,
            'specifications': specifications,
            'company_cars': company_cars,
            'related_cars': [c for c in company_cars if c['_id'] != car_id]
        }
        
        logger.info(f"Retrieved complete data for car '{car_name}'")
        return complete_data
    
    def setup_sample_data(self) -> None:
        """
        Set up sample data for demonstration.
        """
        try:
            # Clear existing data
            self.db.delete_documents('companies', {})
            self.db.delete_documents('cars', {})
            self.db.delete_documents('features', {})
            self.db.delete_documents('specifications', {})
            self.db.delete_documents('car_features', {})
            self.db.delete_documents('car_specifications', {})
            
            # Insert companies
            companies = [
                {'name': 'Maruti Suzuki', 'country': 'India', 'founded_year': 1981},
                {'name': 'Hyundai', 'country': 'South Korea', 'founded_year': 1967},
                {'name': 'Tata Motors', 'country': 'India', 'founded_year': 1945},
                {'name': 'Honda', 'country': 'Japan', 'founded_year': 1948},
            ]
            
            company_ids = []
            for company in companies:
                company_id = self.db.insert_document('companies', company)
                company_ids.append(company_id)
            
            # Insert features
            features = [
                {'name': 'Airbags', 'description': 'Safety airbags for driver and passengers'},
                {'name': 'ABS', 'description': 'Anti-lock Braking System'},
                {'name': 'Power Steering', 'description': 'Electric power assisted steering'},
                {'name': 'Climate Control', 'description': 'Automatic climate control'},
                {'name': 'Cruise Control', 'description': 'Speed maintenance system'},
                {'name': 'Parking Sensors', 'description': 'Reverse parking assistance'},
                {'name': 'Touchscreen Display', 'description': 'Infotainment touchscreen'},
                {'name': 'Bluetooth Connectivity', 'description': 'Bluetooth connectivity'},
                {'name': 'Alloy Wheels', 'description': 'Aluminum alloy wheels'},
                {'name': 'Sunroof', 'description': 'Panoramic sunroof'},
            ]
            
            feature_ids = []
            for feature in features:
                feature_id = self.db.insert_document('features', feature)
                feature_ids.append(feature_id)
            
            # Insert specifications
            specifications = [
                {'name': 'Engine Capacity', 'unit': 'cc'},
                {'name': 'Mileage', 'unit': 'km/l'},
                {'name': 'Power', 'unit': 'bhp'},
                {'name': 'Torque', 'unit': 'Nm'},
                {'name': 'Length', 'unit': 'mm'},
                {'name': 'Width', 'unit': 'mm'},
                {'name': 'Height', 'unit': 'mm'},
                {'name': 'Ground Clearance', 'unit': 'mm'},
                {'name': 'Boot Space', 'unit': 'liters'},
                {'name': 'Fuel Tank Capacity', 'unit': 'liters'},
            ]
            
            spec_ids = []
            for spec in specifications:
                spec_id = self.db.insert_document('specifications', spec)
                spec_ids.append(spec_id)
            
            # Insert cars
            cars = [
                {'name': 'Swift', 'model': 'ZXI+', 'year': 2023, 'price': 820000, 'company_id': company_ids[0]},
                {'name': 'Swift', 'model': 'ZXI', 'year': 2022, 'price': 780000, 'company_id': company_ids[0]},
                {'name': 'Alto', 'model': 'LXi', 'year': 2023, 'price': 420000, 'company_id': company_ids[0]},
                {'name': 'WagonR', 'model': 'ZXI', 'year': 2023, 'price': 580000, 'company_id': company_ids[0]},
                {'name': 'i20', 'model': 'Asta', 'year': 2023, 'price': 980000, 'company_id': company_ids[1]},
                {'name': 'Creta', 'model': 'SX', 'year': 2023, 'price': 1580000, 'company_id': company_ids[1]},
                {'name': 'Nexon', 'model': 'XZ+', 'year': 2023, 'price': 1280000, 'company_id': company_ids[2]},
                {'name': 'Tiago', 'model': 'XZ+', 'year': 2023, 'price': 620000, 'company_id': company_ids[2]},
                {'name': 'City', 'model': 'V', 'year': 2023, 'price': 1180000, 'company_id': company_ids[3]},
                {'name': 'Amaze', 'model': 'VX', 'year': 2023, 'price': 880000, 'company_id': company_ids[3]},
            ]
            
            car_ids = []
            for car in cars:
                car_id = self.db.insert_document('cars', car)
                car_ids.append(car_id)
            
            # Insert car features
            car_features_data = [
                {'car_id': car_ids[0], 'feature_id': feature_ids[0], 'value': 'Dual Airbags'},
                {'car_id': car_ids[0], 'feature_id': feature_ids[1], 'value': 'ABS with EBD'},
                {'car_id': car_ids[0], 'feature_id': feature_ids[2], 'value': 'Electric'},
                {'car_id': car_ids[0], 'feature_id': feature_ids[6], 'value': '7-inch'},
                {'car_id': car_ids[0], 'feature_id': feature_ids[7], 'value': 'Yes'},
                
                {'car_id': car_ids[2], 'feature_id': feature_ids[0], 'value': 'Driver Airbag'},
                {'car_id': car_ids[2], 'feature_id': feature_ids[1], 'value': 'ABS with EBD'},
                {'car_id': car_ids[2], 'feature_id': feature_ids[2], 'value': 'Electric'},
                
                {'car_id': car_ids[4], 'feature_id': feature_ids[0], 'value': '6 Airbags'},
                {'car_id': car_ids[4], 'feature_id': feature_ids[1], 'value': 'ABS with EBD'},
                {'car_id': car_ids[4], 'feature_id': feature_ids[3], 'value': 'Automatic'},
                {'car_id': car_ids[4], 'feature_id': feature_ids[6], 'value': '10-inch'},
                {'car_id': car_ids[4], 'feature_id': feature_ids[8], 'value': 'Diamond Cut'},
                {'car_id': car_ids[4], 'feature_id': feature_ids[9], 'value': 'Yes'},
                
                {'car_id': car_ids[6], 'feature_id': feature_ids[0], 'value': 'Dual Airbags'},
                {'car_id': car_ids[6], 'feature_id': feature_ids[1], 'value': 'ABS with EBD'},
                {'car_id': car_ids[6], 'feature_id': feature_ids[3], 'value': 'Automatic'},
                {'car_id': car_ids[6], 'feature_id': feature_ids[6], 'value': '7-inch'},
                {'car_id': car_ids[6], 'feature_id': feature_ids[7], 'value': 'Yes'},
                
                {'car_id': car_ids[8], 'feature_id': feature_ids[0], 'value': '6 Airbags'},
                {'car_id': car_ids[8], 'feature_id': feature_ids[1], 'value': 'ABS with EBD'},
                {'car_id': car_ids[8], 'feature_id': feature_ids[3], 'value': 'Automatic'},
                {'car_id': car_ids[8], 'feature_id': feature_ids[6], 'value': '8-inch'},
                {'car_id': car_ids[8], 'feature_id': feature_ids[8], 'value': 'Alloy'},
            ]
            
            for cf in car_features_data:
                self.db.insert_document('car_features', cf)
            
            # Insert car specifications
            car_specs_data = [
                {'car_id': car_ids[0], 'specification_id': spec_ids[0], 'value': '1197'},
                {'car_id': car_ids[0], 'specification_id': spec_ids[1], 'value': '21.79'},
                {'car_id': car_ids[0], 'specification_id': spec_ids[2], 'value': '82'},
                {'car_id': car_ids[0], 'specification_id': spec_ids[3], 'value': '112'},
                {'car_id': car_ids[0], 'specification_id': spec_ids[4], 'value': '3840'},
                {'car_id': car_ids[0], 'specification_id': spec_ids[7], 'value': '180'},
                {'car_id': car_ids[0], 'specification_id': spec_ids[8], 'value': '268'},
                {'car_id': car_ids[0], 'specification_id': spec_ids[9], 'value': '37'},
                
                {'car_id': car_ids[2], 'specification_id': spec_ids[0], 'value': '998'},
                {'car_id': car_ids[2], 'specification_id': spec_ids[1], 'value': '22.05'},
                {'car_id': car_ids[2], 'specification_id': spec_ids[2], 'value': '67'},
                {'car_id': car_ids[2], 'specification_id': spec_ids[3], 'value': '89'},
                {'car_id': car_ids[2], 'specification_id': spec_ids[4], 'value': '3530'},
                {'car_id': car_ids[2], 'specification_id': spec_ids[7], 'value': '160'},
                {'car_id': car_ids[2], 'specification_id': spec_ids[8], 'value': '177'},
                {'car_id': car_ids[2], 'specification_id': spec_ids[9], 'value': '35'},
                
                {'car_id': car_ids[4], 'specification_id': spec_ids[0], 'value': '1197'},
                {'car_id': car_ids[4], 'specification_id': spec_ids[1], 'value': '20.35'},
                {'car_id': car_ids[4], 'specification_id': spec_ids[2], 'value': '82'},
                {'car_id': car_ids[4], 'specification_id': spec_ids[3], 'value': '115'},
                {'car_id': car_ids[4], 'specification_id': spec_ids[4], 'value': '3995'},
                {'car_id': car_ids[4], 'specification_id': spec_ids[7], 'value': '170'},
                {'car_id': car_ids[4], 'specification_id': spec_ids[8], 'value': '311'},
                {'car_id': car_ids[4], 'specification_id': spec_ids[9], 'value': '37'},
                
                {'car_id': car_ids[6], 'specification_id': spec_ids[0], 'value': '1497'},
                {'car_id': car_ids[6], 'specification_id': spec_ids[1], 'value': '17.57'},
                {'car_id': car_ids[6], 'specification_id': spec_ids[2], 'value': '118'},
                {'car_id': car_ids[6], 'specification_id': spec_ids[3], 'value': '170'},
                {'car_id': car_ids[6], 'specification_id': spec_ids[4], 'value': '3995'},
                {'car_id': car_ids[6], 'specification_id': spec_ids[7], 'value': '209'},
                {'car_id': car_ids[6], 'specification_id': spec_ids[8], 'value': '350'},
                {'car_id': car_ids[6], 'specification_id': spec_ids[9], 'value': '44'},
                
                {'car_id': car_ids[8], 'specification_id': spec_ids[0], 'value': '1498'},
                {'car_id': car_ids[8], 'specification_id': spec_ids[1], 'value': '18.4'},
                {'car_id': car_ids[8], 'specification_id': spec_ids[2], 'value': '119'},
                {'car_id': car_ids[8], 'specification_id': spec_ids[3], 'value': '145'},
                {'car_id': car_ids[8], 'specification_id': spec_ids[4], 'value': '4442'},
                {'car_id': car_ids[8], 'specification_id': spec_ids[7], 'value': '165'},
                {'car_id': car_ids[8], 'specification_id': spec_ids[8], 'value': '506'},
                {'car_id': car_ids[8], 'specification_id': spec_ids[9], 'value': '40'},
            ]
            
            for cs in car_specs_data:
                self.db.insert_document('car_specifications', cs)
            
            # Create indexes for better performance
            self.db.create_index('cars', ['name', 'model'])
            self.db.create_index('companies', ['name'])
            self.db.create_index('features', ['name'])
            self.db.create_index('specifications', ['name'])
            self.db.create_index('car_features', ['car_id', 'feature_id'])
            self.db.create_index('car_specifications', ['car_id', 'specification_id'])
            
            logger.info("Sample data setup completed successfully!")
            
        except Exception as e:
            logger.error(f"Error setting up sample data: {e}")
            raise
