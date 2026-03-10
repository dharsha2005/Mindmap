# Mind Map Generator from Database

A Python application that generates interactive mind map visualizations from MySQL database data. The application connects to a car database, fetches relational data across multiple tables, and creates beautiful mind maps showing relationships between cars, companies, features, and specifications.

## Features

- **Web Interface**: Modern Flask-based web application with responsive design
- **Database Integration**: Connects to MySQL database with connection pooling
- **Relational Data Mapping**: Automatically detects and visualizes relationships between entities
- **Multiple Visualization Types**: Interactive HTML (Pyvis) and static PNG (Matplotlib) outputs
- **Search Functionality**: Search by car name, features, or specifications
- **Comparison Mode**: Compare multiple cars side-by-side
- **Interactive CLI**: User-friendly command-line interface
- **Export Options**: Save mind maps as PNG, HTML, or text summaries
- **Error Handling**: Graceful handling of missing data and connection errors

## Project Structure

```
project_root/
│
├── database/
│   ├── db_connection.py    # Database connection pooling
│   ├── queries.py          # SQL queries and data retrieval
│   └── mock_db.py          # Mock data for demonstration
│
├── mindmap/
│   ├── graph_builder.py    # NetworkX graph construction
│   └── visualizer.py       # Matplotlib/Pyvis visualization
│
├── templates/              # Flask HTML templates
│   ├── base.html          # Base template with navigation
│   ├── index.html         # Home page
│   ├── result.html        # Mind map display page
│   ├── search.html        # Search interface
│   ├── compare.html       # Car comparison
│   ├── about.html         # About page
│   ├── 404.html          # Error pages
│   └── 500.html
│
├── app.py                  # Command-line application
├── web.py                  # Flask web application
├── run_web.py             # Web interface launcher script
├── requirements.txt        # Python dependencies
├── README.md              # This file
└── database_setup.sql     # Database schema and sample data
```

## Installation

### Prerequisites

- Python 3.8 or higher
- MySQL Server 5.7 or higher
- Git (optional, for cloning)

### Setup Steps

1. **Clone or Download the Project**
   ```bash
   git clone <repository-url>
   cd mindmap-database
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Setup MySQL Database**
   - Install MySQL Server if not already installed
   - Create a database named `car_database`
   - Run the provided schema and sample data script:
   ```bash
   mysql -u root -p < database_setup.sql
   ```

5. **Configure Database Connection**
   - Edit the database connection parameters in `app.py` or use command-line arguments:
   ```bash
   python app.py --db-host localhost --db-name car_database --db-user root --db-password your_password
   ```

## Dependencies

The project requires the following Python packages (automatically installed via `requirements.txt`):

```
mysql-connector-python==8.2.0    # MySQL database connectivity
networkx==3.2.1                  # Graph algorithms and data structures
matplotlib==3.8.2               # Static visualization library
pyvis==0.3.2                    # Interactive network visualizations
numpy==1.26.2                   # Numerical computing
seaborn==0.13.0                 # Statistical visualization
flask==3.0.0                    # Web framework for the UI
```

## Database Schema

The application uses the following database structure:

### Tables

1. **companies** - Car manufacturer information
   - `id` (Primary Key)
   - `name` - Company name
   - `country` - Country of origin
   - `founded_year` - Year founded

2. **cars** - Car information
   - `id` (Primary Key)
   - `name` - Car model name
   - `model` - Specific model variant
   - `year` - Manufacturing year
   - `price` - Price in USD
   - `company_id` (Foreign Key to companies)

3. **features** - Car features
   - `id` (Primary Key)
   - `name` - Feature name
   - `description` - Feature description

4. **specifications** - Technical specifications
   - `id` (Primary Key)
   - `name` - Specification name
   - `unit` - Unit of measurement

5. **car_features** - Many-to-many relationship between cars and features
   - `car_id` (Foreign Key)
   - `feature_id` (Foreign Key)
   - `value` - Feature value or status

6. **car_specifications** - Many-to-many relationship between cars and specifications
   - `car_id` (Foreign Key)
   - `specification_id` (Foreign Key)
   - `value` - Specification value

## Usage

### Web Interface (Easiest Method)

Start the modern web interface:

```bash
python run_web.py
```

Or directly:

```bash
python web.py
```

Then open your browser to `http://localhost:5000`

**Web Interface Features:**
- **Home Page**: Enter car names to generate mind maps instantly
- **Search Page**: Advanced search by car name, features, or specifications
- **Compare Page**: Compare multiple cars side-by-side with interactive visualizations
- **Responsive Design**: Works perfectly on desktop and mobile devices
- **Real-time Generation**: Mind maps are generated on-demand and displayed immediately

### Command Line Interface

#### Interactive Mode

Run the application in interactive mode for command-line usage:

```bash
python app.py --interactive
```

**Available Commands:**
- `car <name>` - Search for a specific car (e.g., `car Swift`)
- `feature <name>` - Search for cars with specific features (e.g., `feature Airbag`)
- `spec <name>` - Search for cars with specific specifications (e.g., `spec Engine`)
- `compare <car1>,<car2>` - Compare multiple cars (e.g., `compare Swift,Alto`)
- `quit` - Exit the application

### Command Line Mode

#### Generate Mind Map for Single Entity

```bash
# Interactive HTML visualization
python app.py --entity "Swift" --viz-type interactive

# Static PNG visualization
python app.py --entity "Swift" --viz-type static

# Both formats
python app.py --entity "Swift" --viz-type both
```

#### Search by Features or Specifications

```bash
# Search by feature
python app.py --type feature --entity "Airbag"

# Search by specification
python app.py --type spec --entity "Engine"
```

#### Compare Multiple Cars

```bash
python app.py --compare "Swift,Alto,WagonR"
```

#### Advanced Options

```bash
# Custom database configuration
python app.py --entity "Swift" --db-host localhost --db-name my_db --db-user myuser --db-password mypass

# Custom output directory
python app.py --entity "Swift" --output my_visualizations
```

## Output Files

The application generates several output files in the specified output directory (default: `output/`):

- **HTML Files**: Interactive mind maps that can be opened in web browsers
- **PNG Files**: Static image visualizations
- **Text Summaries**: Detailed graph statistics and node information

### Example Output Structure

```
output/
├── mindmap_Swift.html          # Interactive visualization
├── mindmap_Swift.png           # Static visualization
├── summary_Swift.txt           # Graph summary
└── comparison.html             # Comparison visualization
```

## Visualization Features

### Node Types and Colors

- **Root Node** (Yellow): Search term or comparison root
- **Car Nodes** (Red): Individual car models
- **Company Nodes** (Teal): Car manufacturers
- **Feature Nodes** (Blue): Car features and amenities
- **Specification Nodes** (Green): Technical specifications

### Interactive Features (HTML)

- **Zoom and Pan**: Navigate through large mind maps
- **Hover Information**: View detailed node information on hover
- **Node Dragging**: Rearrange nodes manually
- **Relationship Labels**: See connection types between nodes

### Static Features (PNG)

- **High Resolution**: 300 DPI for print quality
- **Color Legend**: Node type identification
- **Professional Layout**: Optimized node positioning

## Sample Data

The project includes sample data for demonstration:

### Companies
- Maruti Suzuki (India, 1981)
- Hyundai (South Korea, 1967)
- Tata Motors (India, 1945)

### Cars
- Maruti Swift (2010-2023 models)
- Maruti Alto (2008-2022 models)
- Hyundai i20 (2014-2023 models)

### Features
- Airbags, ABS, Power Steering, Climate Control, etc.

### Specifications
- Engine Capacity, Mileage, Power, Torque, etc.

## Troubleshooting

### Common Issues

1. **Database Connection Error**
   ```
   Error: Access denied for user 'root'@'localhost'
   ```
   **Solution**: Check MySQL credentials and ensure MySQL server is running

2. **Module Import Error**
   ```
   ModuleNotFoundError: No module named 'mysql.connector'
   ```
   **Solution**: Install dependencies with `pip install -r requirements.txt`

3. **Empty Database**
   ```
   No data found for entity: Swift
   ```
   **Solution**: Run the database setup script to populate sample data

4. **Visualization Not Opening**
   ```
   Could not open browser
   ```
   **Solution**: Manually open the HTML file in your web browser

### Debug Mode

Enable debug logging for troubleshooting:

```bash
python app.py --entity "Swift" 2>&1 | tee debug.log
```

## API Reference

### Database Connection

```python
from database.db_connection import get_database_connection

db = get_database_connection(
    host='localhost',
    database='car_database',
    user='root',
    password='your_password'
)
```

### Query Executor

```python
from database.queries import QueryExecutor

executor = QueryExecutor(db)
car_data = executor.get_complete_car_data("Swift")
```

### Graph Builder

```python
from mindmap.graph_builder import GraphBuilder

builder = GraphBuilder()
graph = builder.create_mind_map_graph(car_data, "Swift")
```

### Visualizer

```python
from mindmap.visualizer import MindMapVisualizer

visualizer = MindMapVisualizer("output")
html_path = visualizer.visualize_with_pyvis(graph, "Mind Map")
png_path = visualizer.visualize_with_matplotlib(graph, "Mind Map")
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:

1. Check the troubleshooting section above
2. Review the debug logs in `mindmap_app.log`
3. Create an issue in the project repository

## Changelog

### Version 1.0.0
- Initial release
- Interactive and static mind map generation
- MySQL database integration
- Search and comparison functionality
- Comprehensive error handling
- Sample data and documentation
"# Mindmap" 
