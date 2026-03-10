"""
Main Application - Mind Map Generator from Database
Generates interactive mind map visualizations from MySQL database data.
"""

import sys
import os
import argparse
import logging
from typing import Optional, List
import networkx as nx

# Add project directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'database'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'mindmap'))

from database.db_connection import get_database_connection
from database.queries import QueryExecutor
from database.mock_db import MockDatabaseConnection, MockQueryExecutor
from database.mongodb_connection import get_mongodb_connection
from database.mongodb_queries import CarMongoQueries
from database.mongo_queries import MongoQueryExecutor
from mindmap.graph_builder import GraphBuilder
from mindmap.visualizer import MindMapVisualizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('mindmap_app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class MindMapApp:
    """Main application class for generating mind maps from database data."""
    
    def __init__(self, db_host: str = 'localhost', db_name: str = 'car_database',
                 db_user: str = 'root', db_password: str = '', output_dir: str = 'output',
                 mongodb_uri: str = None):
        """
        Initialize the application.
        
        Args:
            db_host: Database host (for MySQL)
            db_name: Database name
            db_user: Database username
            db_password: Database password
            output_dir: Output directory for visualizations
            mongodb_uri: MongoDB connection URI
        """
        self.db_host = db_host
        self.db_name = db_name
        self.db_user = db_user
        self.db_password = db_password
        self.output_dir = output_dir
        self.mongodb_uri = mongodb_uri or os.getenv('MONGODB_URI')
        
        # Initialize components
        self.db_connection = None
        self.query_executor = None
        self.graph_builder = GraphBuilder()
        self.visualizer = MindMapVisualizer(output_dir)
        self.using_mock_data = False
        self.using_mongo = False
        
        # Initialize database connection
        self._initialize_database()
    
    def _initialize_database(self) -> None:
        """Initialize database connection and test connectivity."""
        try:
            logger.info("Initializing database connection...")
            
            # Try MongoDB first if URI is provided
            if self.mongodb_uri:
                try:
                    logger.info("Attempting MongoDB connection...")
                    self.db_connection = get_mongodb_connection(self.mongodb_uri, self.db_name)
                    
                    if self.db_connection.test_connection():
                        logger.info("MongoDB connection successful!")
                        self.query_executor = CarMongoQueries(self.db_connection)
                        self.using_mongo = True
                        self.using_mock_data = False
                        
                        # Set up sample data if collection is empty
                        if not self.db_connection.find_documents('companies'):
                            logger.info("Setting up sample data in MongoDB...")
                            self.query_executor.setup_sample_data()
                        return
                    else:
                        raise Exception("MongoDB connection test failed")
                        
                except Exception as mongo_error:
                    logger.warning(f"MongoDB connection failed: {mongo_error}")
                    logger.info("Falling back to MySQL...")
            
            # Try MySQL
            try:
                self.db_connection = get_database_connection(
                    host=self.db_host,
                    database=self.db_name,
                    user=self.db_user,
                    password=self.db_password
                )
                
                # Test connection
                if self.db_connection.test_connection():
                    logger.info("MySQL database connection successful!")
                    self.query_executor = QueryExecutor(self.db_connection)
                    self.using_mongo = False
                    self.using_mock_data = False
                else:
                    raise Exception("MySQL connection test failed")
                    
            except Exception as mysql_error:
                logger.warning(f"MySQL connection failed: {mysql_error}")
                logger.info("Falling back to mock data for demonstration...")
                
                # Fall back to mock data
                self.db_connection = MockDatabaseConnection()
                self.query_executor = MockQueryExecutor(self.db_connection)
                self.using_mongo = False
                self.using_mock_data = True
                logger.info("Mock database initialized successfully!")
                
        except Exception as e:
            logger.error(f"Failed to initialize database connection: {e}")
            logger.error("Please check your database configuration and ensure database server is running.")
            sys.exit(1)
    
    def generate_mind_map(self, entity_name: str, visualization_type: str = 'interactive') -> str:
        """
        Generate mind map for a given entity.
        
        Args:
            entity_name: Name of the entity to search for
            visualization_type: Type of visualization ('interactive', 'static', 'both')
            
        Returns:
            Path to generated visualization file
        """
        logger.info(f"Generating mind map for entity: {entity_name}")
        
        try:
            # Get complete car data
            car_data = self.query_executor.get_complete_car_data(entity_name)
            
            if not car_data:
                logger.warning(f"No data found for entity: {entity_name}")
                return ""
            
            # Build graph
            graph = self.graph_builder.create_mind_map_graph(car_data, entity_name)
            
            if graph.number_of_nodes() == 0:
                logger.warning("No graph could be created from the data")
                return ""
            
            # Generate visualization
            title = f"Mind Map: {car_data['car']['name']} {car_data['car']['model']}"
            
            output_files = []
            
            if visualization_type in ['interactive', 'both']:
                html_path = self.visualizer.visualize_with_pyvis(
                    graph, title, 
                    save_path=os.path.join(self.output_dir, f"mindmap_{entity_name}.html"),
                    open_browser=False
                )
                output_files.append(html_path)
            
            if visualization_type in ['static', 'both']:
                png_path = self.visualizer.visualize_with_matplotlib(
                    graph, title,
                    save_path=os.path.join(self.output_dir, f"mindmap_{entity_name}.png"),
                    show=False
                )
                output_files.append(png_path)
            
            # Export summary
            summary_path = self.visualizer.export_graph_summary(
                graph, 
                os.path.join(self.output_dir, f"summary_{entity_name}.txt")
            )
            output_files.append(summary_path)
            
            # Log statistics
            stats = self.graph_builder.get_graph_statistics()
            logger.info(f"Generated mind map with {stats['nodes']} nodes and {stats['edges']} edges")
            logger.info(f"Node types: {stats['node_types']}")
            
            return output_files[0] if output_files else ""
            
        except Exception as e:
            logger.error(f"Error generating mind map for '{entity_name}': {e}")
            return ""
    
    def generate_comparison(self, entity_names: List[str], comparison_type: str = 'feature') -> str:
        """
        Generate comparison mind map for multiple entities.
        
        Args:
            entity_names: List of entity names to compare
            comparison_type: Type of comparison ('feature', 'specification', 'company')
            
        Returns:
            Path to generated comparison file
        """
        logger.info(f"Generating comparison for entities: {entity_names}")
        
        try:
            # Get data for all entities
            cars_data = []
            for entity_name in entity_names:
                car_data = self.query_executor.get_complete_car_data(entity_name)
                if car_data:
                    cars_data.append(car_data)
                else:
                    logger.warning(f"No data found for entity: {entity_name}")
            
            if len(cars_data) < 2:
                logger.error("At least 2 entities with valid data are required for comparison")
                return ""
            
            # Build comparison graph
            graph = self.graph_builder.create_comparison_graph(cars_data, comparison_type)
            
            # Generate visualization
            title = f"Car Comparison: {', '.join([car['car']['name'] for car in cars_data])}"
            
            output_path = self.visualizer.create_comparison_visualization(
                [graph], [title], output_format="html"
            )
            
            logger.info(f"Comparison visualization saved to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating comparison: {e}")
            return ""
    
    def search_and_visualize(self, search_type: str, search_term: str) -> str:
        """
        Search by specific criteria and visualize results.
        
        Args:
            search_type: Type of search ('car', 'feature', 'specification')
            search_term: Search term
            
        Returns:
            Path to generated visualization file
        """
        logger.info(f"Searching by {search_type}: {search_term}")
        
        try:
            # Perform search based on type
            if search_type == 'car':
                results = self.query_executor.find_car_by_name(search_term)
            elif search_type == 'feature':
                results = self.query_executor.search_by_feature(search_term)
            elif search_type == 'specification':
                results = self.query_executor.search_by_specification(search_term)
            else:
                logger.error(f"Invalid search type: {search_type}")
                return ""
            
            if not results:
                logger.warning(f"No results found for {search_type}: {search_term}")
                return ""
            
            # Create visualization for multiple results
            graphs = []
            titles = []
            
            for i, result in enumerate(results[:5]):  # Limit to 5 results
                if search_type == 'car':
                    car_data = self.query_executor.get_complete_car_data(result['name'])
                    if car_data:
                        graph = self.graph_builder.create_mind_map_graph(car_data, search_term)
                        title = f"{result['name']} {result.get('model', '')}"
                else:
                    # For feature/specification searches, create simple graphs
                    graph = nx.DiGraph()
                    root_id = self.graph_builder._add_node('root', f"Search: {search_term}")
                    result_id = self.graph_builder._add_node('car', f"{result['name']} {result.get('model', '')}")
                    graph.add_edge(root_id, result_id)
                    title = f"{result['name']} {result.get('model', '')}"
                
                graphs.append(graph)
                titles.append(title)
            
            # Generate comparison visualization
            output_path = self.visualizer.create_comparison_visualization(
                graphs, titles, output_format="html"
            )
            
            logger.info(f"Search results visualization saved to: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error in search and visualize: {e}")
            return ""
    
    def interactive_mode(self) -> None:
        """Run the application in interactive mode."""
        print("\n" + "="*60)
        print("    Mind Map Generator - Interactive Mode")
        print("="*60)
        
        if self.using_mongo:
            print(f"\n🍃 Using MongoDB Cloud Database")
            print(f"Connected to: {self.mongodb_uri[:50]}...")
        elif self.using_mock_data:
            print("\n🔶 Using Mock Data Mode")
            print("Database not available, so we're using sample data for demonstration.")
        else:
            print("\n🐬 Using MySQL Database")
        
        print("\nAvailable sample cars: Swift, Alto, WagonR, i20, Creta, Nexon, Tiago, City, Amaze")
        print("\nThis application generates mind maps from car database data.")
        print("You can search for cars, features, or specifications.")
        print("\nAvailable commands:")
        print("  'car <name>'     - Search for a specific car")
        print("  'feature <name>' - Search for cars with specific features")
        print("  'spec <name>'    - Search for cars with specific specifications")
        print("  'compare <car1>,<car2>' - Compare multiple cars")
        print("  'quit'           - Exit the application")
        print("-"*60)
        
        while True:
            try:
                user_input = input("\nEnter your search query: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye!")
                    break
                
                if not user_input:
                    continue
                
                # Parse command
                parts = user_input.split(maxsplit=1)
                if len(parts) < 2:
                    print("Invalid command. Please use: <type> <search_term>")
                    continue
                
                command, search_term = parts[0].lower(), parts[1]
                
                # Execute command
                if command == 'car':
                    output_path = self.generate_mind_map(search_term, visualization_type='both')
                    if output_path:
                        print(f"\n✓ Mind map generated successfully!")
                        print(f"  Interactive: {os.path.join(self.output_dir, f'mindmap_{search_term}.html')}")
                        print(f"  Static: {os.path.join(self.output_dir, f'mindmap_{search_term}.png')}")
                        print(f"  Summary: {os.path.join(self.output_dir, f'summary_{search_term}.txt')}")
                    else:
                        print(f"✗ No data found for car: {search_term}")
                
                elif command == 'feature':
                    output_path = self.search_and_visualize('feature', search_term)
                    if output_path:
                        print(f"\n✓ Feature search visualization generated!")
                        print(f"  Output: {output_path}")
                    else:
                        print(f"✗ No cars found with feature: {search_term}")
                
                elif command in ['spec', 'specification']:
                    output_path = self.search_and_visualize('specification', search_term)
                    if output_path:
                        print(f"\n✓ Specification search visualization generated!")
                        print(f"  Output: {output_path}")
                    else:
                        print(f"✗ No cars found with specification: {search_term}")
                
                elif command == 'compare':
                    car_names = [name.strip() for name in search_term.split(',')]
                    if len(car_names) < 2:
                        print("Please provide at least 2 car names separated by commas")
                        continue
                    
                    output_path = self.generate_comparison(car_names)
                    if output_path:
                        print(f"\n✓ Comparison visualization generated!")
                        print(f"  Output: {output_path}")
                    else:
                        print(f"✗ Could not generate comparison for: {', '.join(car_names)}")
                
                else:
                    print(f"Unknown command: {command}")
                    print("Available commands: car, feature, spec, compare, quit")
                
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                logger.error(f"Error in interactive mode: {e}")
                print(f"An error occurred: {e}")


def main():
    """Main entry point for the application."""
    parser = argparse.ArgumentParser(description='Generate mind maps from database data')
    parser.add_argument('--entity', '-e', type=str, help='Entity name to search for')
    parser.add_argument('--type', '-t', type=str, choices=['car', 'feature', 'spec'],
                       default='car', help='Search type')
    parser.add_argument('--output', '-o', type=str, default='output', help='Output directory')
    parser.add_argument('--viz-type', '-v', type=str, choices=['interactive', 'static', 'both'],
                       default='interactive', help='Visualization type')
    parser.add_argument('--compare', '-c', type=str, help='Comma-separated list of entities to compare')
    parser.add_argument('--db-host', type=str, default='localhost', help='Database host')
    parser.add_argument('--db-name', type=str, default='car_database', help='Database name')
    parser.add_argument('--db-user', type=str, default='root', help='Database user')
    parser.add_argument('--db-password', type=str, default='', help='Database password')
    parser.add_argument('--mongodb-uri', type=str, help='MongoDB connection URI')
    parser.add_argument('--interactive', '-i', action='store_true', help='Run in interactive mode')
    
    args = parser.parse_args()
    
    try:
        # Initialize application
        app = MindMapApp(
            db_host=args.db_host,
            db_name=args.db_name,
            db_user=args.db_user,
            db_password=args.db_password,
            output_dir=args.output,
            mongodb_uri=args.mongodb_uri
        )
        
        if args.interactive:
            # Run in interactive mode
            app.interactive_mode()
        elif args.compare:
            # Comparison mode
            entity_names = [name.strip() for name in args.compare.split(',')]
            output_path = app.generate_comparison(entity_names)
            if output_path:
                print(f"Comparison visualization saved to: {output_path}")
            else:
                print("Failed to generate comparison")
        elif args.entity:
            # Single entity mode
            output_path = app.generate_mind_map(args.entity, args.viz_type)
            if output_path:
                print(f"Mind map saved to: {output_path}")
            else:
                print(f"No data found for entity: {args.entity}")
        else:
            # Default to interactive mode
            print("No arguments provided. Starting interactive mode...")
            app.interactive_mode()
            
    except KeyboardInterrupt:
        print("\nApplication interrupted by user.")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
