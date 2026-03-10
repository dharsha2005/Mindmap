"""
Web Interface for Mind Map Generator
Flask-based web application for interactive mind map generation.
"""

from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
import os
import sys
import logging
from typing import Optional

# Add project directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'database'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'mindmap'))

from database.db_connection import get_database_connection
from database.queries import QueryExecutor
from database.mock_db import MockDatabaseConnection, MockQueryExecutor
from database.mongo_queries import MongoQueryExecutor
from mindmap.graph_builder import GraphBuilder
from mindmap.visualizer import MindMapVisualizer

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = 'mindmap_generator_secret_key_2024'
app.config['OUTPUT_DIR'] = 'output'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

class WebMindMapApp:
    """Web interface for mind map generation."""

    def __init__(self):
        """Initialize the web application."""
        self.db_connection = None
        self.query_executor = None
        self.graph_builder = GraphBuilder()
        self.visualizer = MindMapVisualizer(app.config['OUTPUT_DIR'])
        self.using_mock_data = False
        self.using_mongo = False
        self._initialize_database()

    def _initialize_database(self) -> None:
        """Initialize database connection."""
        try:
            logger.info("Initializing database connection for web app...")

            # Try to connect to MySQL first
            try:
                self.db_connection = get_database_connection(
                    host='localhost',
                    database='car_database',
                    user='root',
                    password=''
                )

                if self.db_connection.test_connection():
                    logger.info("MySQL database connection successful!")
                    self.query_executor = QueryExecutor(self.db_connection)
                    self.using_mock_data = False
                    self.using_mongo = False
                    return
                else:
                    raise Exception("MySQL connection test failed")

            except Exception as mysql_error:
                logger.warning(f"MySQL connection failed: {mysql_error}")
                logger.info("Trying MongoDB dataset (cars.csv) ...")

                try:
                    # Use Mongo-backed dataset loaded from cars.csv
                    self.query_executor = MongoQueryExecutor()
                    # Simple connectivity test
                    _test = self.query_executor.find_car_by_name("Swift")
                    logger.info(
                        "MongoDB connection successful, using cars_raw collection "
                        "for mind map data ({} sample matches for 'Swift').".format(len(_test))
                    )
                    self.using_mock_data = False
                    self.using_mongo = True
                    return
                except Exception as mongo_error:
                    logger.warning(f"MongoDB connection failed: {mongo_error}")
                    logger.info("Falling back to in-memory mock data for demonstration...")

                    self.db_connection = MockDatabaseConnection()
                    self.query_executor = MockQueryExecutor(self.db_connection)
                    self.using_mock_data = True
                    self.using_mongo = False
                    logger.info("Mock database initialized successfully!")

        except Exception as e:
            logger.error(f"Failed to initialize database connection: {e}")
            raise

    def generate_mind_map(self, entity_name: str, visualization_type: str = 'interactive') -> Optional[str]:
        """Generate mind map for a given entity."""
        try:
            # Get complete car data
            car_data = self.query_executor.get_complete_car_data(entity_name)

            if not car_data:
                return None

            # Build graph
            graph = self.graph_builder.create_mind_map_graph(car_data, entity_name)

            if graph.number_of_nodes() == 0:
                return None

            # Generate visualization
            title = f"Mind Map: {car_data['car']['name']} {car_data['car']['model']}"

            if visualization_type == 'interactive':
                html_path = self.visualizer.visualize_with_pyvis(
                    graph, title,
                    save_path=os.path.join(app.config['OUTPUT_DIR'], f"mindmap_{entity_name}.html"),
                    open_browser=False
                )
                return html_path
            else:
                png_path = self.visualizer.visualize_with_matplotlib(
                    graph, title,
                    save_path=os.path.join(app.config['OUTPUT_DIR'], f"mindmap_{entity_name}.png"),
                    show=False
                )
                return png_path

        except Exception as e:
            logger.error(f"Error generating mind map for '{entity_name}': {e}")
            return None

    def search_cars(self, search_term: str, search_type: str = 'car') -> list:
        """Search for cars based on type."""
        try:
            if search_type == 'car':
                results = self.query_executor.find_car_by_name(search_term)
            elif search_type == 'feature':
                results = self.query_executor.search_by_feature(search_term)
            elif search_type == 'specification':
                results = self.query_executor.search_by_specification(search_term)
            else:
                return []

            return results[:10]  # Limit results
        except Exception as e:
            logger.error(f"Error searching for '{search_term}': {e}")
            return []

# Initialize the web app
web_app = WebMindMapApp()

@app.route('/')
def index():
    """Home page."""
    return render_template('index.html', using_mock_data=web_app.using_mock_data)

@app.route('/generate', methods=['POST'])
def generate():
    """Generate mind map."""
    entity_name = request.form.get('entity_name', '').strip()

    if not entity_name:
        flash('Please enter a car name.', 'error')
        return redirect(url_for('index'))

    # Generate mind map
    html_path = web_app.generate_mind_map(entity_name, 'interactive')

    if html_path:
        # Extract filename for serving
        filename = os.path.basename(html_path)
        flash(f'Mind map generated successfully for "{entity_name}"!', 'success')
        return render_template('result.html',
                             entity_name=entity_name,
                             mindmap_file=filename,
                             using_mock_data=web_app.using_mock_data)
    else:
        flash(f'No data found for "{entity_name}". Please try a different car name.', 'error')
        return redirect(url_for('index'))

@app.route('/search', methods=['GET', 'POST'])
def search():
    """Search for cars."""
    if request.method == 'POST':
        search_term = request.form.get('search_term', '').strip()
        search_type = request.form.get('search_type', 'car')

        if not search_term:
            flash('Please enter a search term.', 'error')
            return redirect(url_for('search'))

        results = web_app.search_cars(search_term, search_type)

        return render_template('search.html',
                             search_term=search_term,
                             search_type=search_type,
                             results=results,
                             using_mock_data=web_app.using_mock_data)
    else:
        return render_template('search.html', using_mock_data=web_app.using_mock_data)

@app.route('/compare', methods=['GET', 'POST'])
def compare():
    """Compare multiple cars."""
    if request.method == 'POST':
        car_names = request.form.get('car_names', '').strip()

        if not car_names:
            flash('Please enter car names to compare.', 'error')
            return redirect(url_for('compare'))

        # Parse car names
        cars = [name.strip() for name in car_names.split(',') if name.strip()]

        if len(cars) < 2:
            flash('Please enter at least 2 car names separated by commas.', 'error')
            return redirect(url_for('compare'))

        if len(cars) > 4:
            flash('Please compare no more than 4 cars at once.', 'error')
            return redirect(url_for('compare'))

        # Generate comparison
        try:
            # Get data for all cars
            cars_data = []
            for car_name in cars:
                car_data = web_app.query_executor.get_complete_car_data(car_name)
                if car_data:
                    cars_data.append(car_data)

            if len(cars_data) < 2:
                flash('Could not find data for at least 2 cars. Please check the names.', 'error')
                return redirect(url_for('compare'))

            # Build comparison graph
            graph = web_app.graph_builder.create_comparison_graph(cars_data, 'feature')

            # Generate visualization
            title = f"Car Comparison: {', '.join([car['car']['name'] for car in cars_data])}"
            html_path = web_app.visualizer.visualize_with_pyvis(
                graph, title,
                save_path=os.path.join(app.config['OUTPUT_DIR'], f"comparison_{'_'.join(cars)}.html"),
                open_browser=False
            )

            if html_path:
                filename = os.path.basename(html_path)
                flash(f'Comparison generated successfully!', 'success')
                return render_template('result.html',
                                     entity_name=f"Comparison: {', '.join(cars)}",
                                     mindmap_file=filename,
                                     using_mock_data=web_app.using_mock_data)
            else:
                flash('Failed to generate comparison.', 'error')
                return redirect(url_for('compare'))

        except Exception as e:
            logger.error(f"Error generating comparison: {e}")
            flash('An error occurred while generating the comparison.', 'error')
            return redirect(url_for('compare'))
    else:
        return render_template('compare.html', using_mock_data=web_app.using_mock_data)

@app.route('/output/<filename>')
def serve_output(filename):
    """Serve generated output files."""
    return send_from_directory(app.config['OUTPUT_DIR'], filename)

@app.route('/about')
def about():
    """About page."""
    return render_template('about.html', using_mock_data=web_app.using_mock_data)

@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors."""
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors."""
    return render_template('500.html'), 500

if __name__ == '__main__':
    # Ensure output directory exists
    os.makedirs(app.config['OUTPUT_DIR'], exist_ok=True)

    # Run the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)