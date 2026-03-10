"""
Demo Database Module
Provides mock data for demonstration when MySQL is not available.
"""

import logging
from typing import Dict, Any, List
import random
from .queries import CarQueries

# Set debug level
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


class MockDatabaseConnection:
    """Mock database connection for demonstration purposes."""
    
    def __init__(self):
        """Initialize mock database with sample data."""
        self.mock_data = self._create_mock_data()
    
    def _create_mock_data(self) -> Dict[str, Any]:
        """Create comprehensive mock data for demonstration."""
        return {
            'companies': [
                {'id': 1, 'name': 'Maruti Suzuki', 'country': 'India', 'founded_year': 1981},
                {'id': 2, 'name': 'Hyundai', 'country': 'South Korea', 'founded_year': 1967},
                {'id': 3, 'name': 'Tata Motors', 'country': 'India', 'founded_year': 1945},
                {'id': 4, 'name': 'Honda', 'country': 'Japan', 'founded_year': 1948},
            ],
            'cars': [
                {'id': 1, 'name': 'Swift', 'model': 'ZXI+', 'year': 2023, 'price': 820000.00, 'company_id': 1},
                {'id': 2, 'name': 'Swift', 'model': 'ZXI', 'year': 2022, 'price': 780000.00, 'company_id': 1},
                {'id': 3, 'name': 'Alto', 'model': 'LXi', 'year': 2023, 'price': 420000.00, 'company_id': 1},
                {'id': 4, 'name': 'WagonR', 'model': 'ZXI', 'year': 2023, 'price': 580000.00, 'company_id': 1},
                {'id': 5, 'name': 'i20', 'model': 'Asta', 'year': 2023, 'price': 980000.00, 'company_id': 2},
                {'id': 6, 'name': 'Creta', 'model': 'SX', 'year': 2023, 'price': 1580000.00, 'company_id': 2},
                {'id': 7, 'name': 'Nexon', 'model': 'XZ+', 'year': 2023, 'price': 1280000.00, 'company_id': 3},
                {'id': 8, 'name': 'Tiago', 'model': 'XZ+', 'year': 2023, 'price': 620000.00, 'company_id': 3},
                {'id': 9, 'name': 'City', 'model': 'V', 'year': 2023, 'price': 1180000.00, 'company_id': 4},
                {'id': 10, 'name': 'Amaze', 'model': 'VX', 'year': 2023, 'price': 880000.00, 'company_id': 4},
            ],
            'features': [
                {'id': 1, 'name': 'Airbags', 'description': 'Safety airbags for driver and passengers'},
                {'id': 2, 'name': 'ABS', 'description': 'Anti-lock Braking System'},
                {'id': 3, 'name': 'Power Steering', 'description': 'Electric power assisted steering'},
                {'id': 4, 'name': 'Climate Control', 'description': 'Automatic climate control'},
                {'id': 5, 'name': 'Cruise Control', 'description': 'Speed maintenance system'},
                {'id': 6, 'name': 'Parking Sensors', 'description': 'Reverse parking assistance'},
                {'id': 7, 'name': 'Touchscreen Display', 'description': 'Infotainment touchscreen'},
                {'id': 8, 'name': 'Bluetooth Connectivity', 'description': 'Bluetooth connectivity'},
                {'id': 9, 'name': 'Alloy Wheels', 'description': 'Aluminum alloy wheels'},
                {'id': 10, 'name': 'Sunroof', 'description': 'Panoramic sunroof'},
            ],
            'specifications': [
                {'id': 1, 'name': 'Engine Capacity', 'unit': 'cc'},
                {'id': 2, 'name': 'Mileage', 'unit': 'km/l'},
                {'id': 3, 'name': 'Power', 'unit': 'bhp'},
                {'id': 4, 'name': 'Torque', 'unit': 'Nm'},
                {'id': 5, 'name': 'Length', 'unit': 'mm'},
                {'id': 6, 'name': 'Width', 'unit': 'mm'},
                {'id': 7, 'name': 'Height', 'unit': 'mm'},
                {'id': 8, 'name': 'Ground Clearance', 'unit': 'mm'},
                {'id': 9, 'name': 'Boot Space', 'unit': 'liters'},
                {'id': 10, 'name': 'Fuel Tank Capacity', 'unit': 'liters'},
            ],
            'car_features': [
                {'car_id': 1, 'feature_id': 1, 'value': 'Dual Airbags'},
                {'car_id': 1, 'feature_id': 2, 'value': 'ABS with EBD'},
                {'car_id': 1, 'feature_id': 3, 'value': 'Electric'},
                {'car_id': 1, 'feature_id': 7, 'value': '7-inch'},
                {'car_id': 1, 'feature_id': 8, 'value': 'Yes'},
                
                {'car_id': 3, 'feature_id': 1, 'value': 'Driver Airbag'},
                {'car_id': 3, 'feature_id': 2, 'value': 'ABS with EBD'},
                {'car_id': 3, 'feature_id': 3, 'value': 'Electric'},
                
                {'car_id': 5, 'feature_id': 1, 'value': '6 Airbags'},
                {'car_id': 5, 'feature_id': 2, 'value': 'ABS with EBD'},
                {'car_id': 5, 'feature_id': 4, 'value': 'Automatic'},
                {'car_id': 5, 'feature_id': 7, 'value': '10-inch'},
                {'car_id': 5, 'feature_id': 9, 'value': 'Diamond Cut'},
                {'car_id': 5, 'feature_id': 10, 'value': 'Yes'},
                
                {'car_id': 7, 'feature_id': 1, 'value': 'Dual Airbags'},
                {'car_id': 7, 'feature_id': 2, 'value': 'ABS with EBD'},
                {'car_id': 7, 'feature_id': 4, 'value': 'Automatic'},
                {'car_id': 7, 'feature_id': 7, 'value': '7-inch'},
                {'car_id': 7, 'feature_id': 8, 'value': 'Yes'},
                
                {'car_id': 9, 'feature_id': 1, 'value': '6 Airbags'},
                {'car_id': 9, 'feature_id': 2, 'value': 'ABS with EBD'},
                {'car_id': 9, 'feature_id': 4, 'value': 'Automatic'},
                {'car_id': 9, 'feature_id': 7, 'value': '8-inch'},
                {'car_id': 9, 'feature_id': 9, 'value': 'Alloy'},
                {'car_id': 9, 'feature_id': 15, 'value': 'Leather'},
            ],
            'car_specifications': [
                {'car_id': 1, 'specification_id': 1, 'value': '1197'},
                {'car_id': 1, 'specification_id': 2, 'value': '21.79'},
                {'car_id': 1, 'specification_id': 3, 'value': '82'},
                {'car_id': 1, 'specification_id': 4, 'value': '112'},
                {'car_id': 1, 'specification_id': 5, 'value': '3840'},
                {'car_id': 1, 'specification_id': 8, 'value': '180'},
                {'car_id': 1, 'specification_id': 9, 'value': '268'},
                {'car_id': 1, 'specification_id': 10, 'value': '37'},
                
                {'car_id': 3, 'specification_id': 1, 'value': '998'},
                {'car_id': 3, 'specification_id': 2, 'value': '22.05'},
                {'car_id': 3, 'specification_id': 3, 'value': '67'},
                {'car_id': 3, 'specification_id': 4, 'value': '89'},
                {'car_id': 3, 'specification_id': 5, 'value': '3530'},
                {'car_id': 3, 'specification_id': 8, 'value': '160'},
                {'car_id': 3, 'specification_id': 9, 'value': '177'},
                {'car_id': 3, 'specification_id': 10, 'value': '35'},
                
                {'car_id': 5, 'specification_id': 1, 'value': '1197'},
                {'car_id': 5, 'specification_id': 2, 'value': '20.35'},
                {'car_id': 5, 'specification_id': 3, 'value': '82'},
                {'car_id': 5, 'specification_id': 4, 'value': '115'},
                {'car_id': 5, 'specification_id': 5, 'value': '3995'},
                {'car_id': 5, 'specification_id': 8, 'value': '170'},
                {'car_id': 5, 'specification_id': 9, 'value': '311'},
                {'car_id': 5, 'specification_id': 10, 'value': '37'},
                
                {'car_id': 7, 'specification_id': 1, 'value': '1497'},
                {'car_id': 7, 'specification_id': 2, 'value': '17.57'},
                {'car_id': 7, 'specification_id': 3, 'value': '118'},
                {'car_id': 7, 'specification_id': 4, 'value': '170'},
                {'car_id': 7, 'specification_id': 5, 'value': '3995'},
                {'car_id': 7, 'specification_id': 8, 'value': '209'},
                {'car_id': 7, 'specification_id': 9, 'value': '350'},
                {'car_id': 7, 'specification_id': 10, 'value': '44'},
                
                {'car_id': 9, 'specification_id': 1, 'value': '1498'},
                {'car_id': 9, 'specification_id': 2, 'value': '18.4'},
                {'car_id': 9, 'specification_id': 3, 'value': '119'},
                {'car_id': 9, 'specification_id': 4, 'value': '145'},
                {'car_id': 9, 'specification_id': 5, 'value': '4442'},
                {'car_id': 9, 'specification_id': 8, 'value': '165'},
                {'car_id': 9, 'specification_id': 9, 'value': '506'},
                {'car_id': 9, 'specification_id': 10, 'value': '40'},
            ]
        }
    
    def test_connection(self) -> bool:
        """Test mock connection (always returns True)."""
        return True
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """Mock query execution."""
        print(f"DEBUG: Mock execute_query called with query: {query} and params: {params}")
        
        # Normalize query for matching
        query_norm = ' '.join(query.split())
        
        # Simulate different queries based on query content
        if "SELECT c.id, c.name, c.model, c.year, c.price" in query_norm and "JOIN companies" in query_norm:
            # Car search query (GET_CAR_BY_NAME)
            search_term = params[0] if params and len(params) > 0 else ""
            search_term = search_term.replace('%', '').lower()
            
            print(f"DEBUG: Searching for cars with term: '{search_term}'")
            
            results = []
            for car in self.mock_data['cars']:
                company = next((c for c in self.mock_data['companies'] if c['id'] == car['company_id']), {})
                
                car_name_lower = car['name'].lower()
                car_model_lower = car['model'].lower()
                
                print(f"DEBUG: Checking car: {car['name']} {car['model']} - name: '{car_name_lower}', model: '{car_model_lower}'")
                
                if search_term in car_name_lower or search_term in car_model_lower:
                    car_result = car.copy()
                    car_result['company_id'] = company['id']
                    car_result['company_name'] = company['name']
                    car_result['country'] = company['country']
                    results.append(car_result)
                    print(f"DEBUG: Match found: {car['name']} {car['model']}")
            
            print(f"DEBUG: Car search returned {len(results)} results")
            return results
        
        elif "SELECT f.id, f.name, f.description, cf.value" in query_norm:
            # Car features query
            car_id = params[0] if params else 0
            
            results = []
            for cf in self.mock_data['car_features']:
                if cf['car_id'] == car_id:
                    feature = next((f for f in self.mock_data['features'] if f['id'] == cf['feature_id']), {})
                    result = feature.copy()
                    result['value'] = cf['value']
                    results.append(result)
            
            return results
        
        elif "SELECT s.id, s.name, s.unit, cs.value" in query_norm:
            # Car specifications query
            car_id = params[0] if params else 0
            
            results = []
            for cs in self.mock_data['car_specifications']:
                if cs['car_id'] == car_id:
                    spec = next((s for s in self.mock_data['specifications'] if s['id'] == cs['specification_id']), {})
                    result = spec.copy()
                    result['value'] = cs['value']
                    results.append(result)
            
            return results
        
        elif "SELECT c.id, c.name, c.model, c.year, c.price" in query_norm and "company_id" in query_norm:
            # Company cars query
            company_id = params[0] if params else 0
            
            results = []
            for car in self.mock_data['cars']:
                if car['company_id'] == company_id:
                    results.append(car.copy())
            
            return results
        
        return []
    
    def close_pool(self) -> None:
        """Mock close pool method."""
        pass


class MockQueryExecutor:
    """Mock query executor for demonstration."""
    
    def __init__(self, db_connection):
        """Initialize mock query executor."""
        self.db = db_connection
        self.queries = CarQueries()
    
    def find_car_by_name(self, car_name: str) -> List[Dict[str, Any]]:
        """Find cars by name using mock data."""
        search_pattern = f"%{car_name}%"
        logger.info(f"Mock search for car: '{car_name}' with pattern: '{search_pattern}'")
        
        # Use the actual SQL query that would be used
        sql_query = """
            SELECT c.id, c.name, c.model, c.year, c.price, 
                   comp.id as company_id, comp.name as company_name, comp.country
            FROM cars c
            JOIN companies comp ON c.company_id = comp.id
            WHERE c.name LIKE %s OR c.model LIKE %s
        """
        
        results = self.db.execute_query(sql_query, (search_pattern, search_pattern))
        logger.info(f"Mock search results: {len(results)} cars found")
        for result in results:
            logger.info(f"Found car: {result.get('name', 'Unknown')} {result.get('model', '')}")
        return results
    
    def get_car_details(self, car_id: int) -> Optional[Dict[str, Any]]:
        """Get car details using mock data."""
        results = self.db.execute_query("", (car_id,))
        return results[0] if results else None
    
    def get_car_features(self, car_id: int) -> List[Dict[str, Any]]:
        """Get car features using mock data."""
        return self.db.execute_query(self.queries.GET_CAR_FEATURES, (car_id,))
    
    def get_car_specifications(self, car_id: int) -> List[Dict[str, Any]]:
        """Get car specifications using mock data."""
        return self.db.execute_query(self.queries.GET_CAR_SPECIFICATIONS, (car_id,))
    
    def get_company_cars(self, company_id: int) -> List[Dict[str, Any]]:
        """Get company cars using mock data."""
        return self.db.execute_query(self.queries.GET_COMPANY_CARS, (company_id,))
    
    def search_by_feature(self, feature_name: str) -> List[Dict[str, Any]]:
        """Search by feature using mock data."""
        search_pattern = f"%{feature_name}%"
        
        results = []
        for feature in self.db.mock_data['features']:
            if search_pattern.replace('%', '').lower() in feature['name'].lower():
                # Find cars with this feature
                for cf in self.db.mock_data['car_features']:
                    if cf['feature_id'] == feature['id']:
                        car = next((c for c in self.db.mock_data['cars'] if c['id'] == cf['car_id']), {})
                        company = next((c for c in self.db.mock_data['companies'] if c['id'] == car['company_id']), {})
                        
                        car_result = car.copy()
                        car_result['company_name'] = company['name']
                        results.append(car_result)
        
        return results
    
    def search_by_specification(self, spec_name: str) -> List[Dict[str, Any]]:
        """Search by specification using mock data."""
        search_pattern = f"%{spec_name}%"
        
        results = []
        for spec in self.db.mock_data['specifications']:
            if search_pattern.replace('%', '').lower() in spec['name'].lower():
                # Find cars with this specification
                for cs in self.db.mock_data['car_specifications']:
                    if cs['specification_id'] == spec['id']:
                        car = next((c for c in self.db.mock_data['cars'] if c['id'] == cs['car_id']), {})
                        company = next((c for c in self.db.mock_data['companies'] if c['id'] == car['company_id']), {})
                        
                        car_result = car.copy()
                        car_result['company_name'] = company['name']
                        results.append(car_result)
        
        return results
    
    def get_all_companies(self) -> List[Dict[str, Any]]:
        """Get all companies using mock data."""
        return self.db.mock_data['companies']
    
    def get_complete_car_data(self, car_name: str) -> Dict[str, Any]:
        """Get complete car data using mock data."""
        cars = self.find_car_by_name(car_name)
        if not cars:
            return {}
        
        # Use the first matching car
        car = cars[0]
        car_id = car['id']
        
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
            'related_cars': [c for c in company_cars if c['id'] != car_id]
        }
        
        return complete_data
