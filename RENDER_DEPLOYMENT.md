# Render Deployment Guide for Mind Map Generator

## Environment Variables Required for Render

Create these environment variables in your Render dashboard:

### Database Configuration
```
MONGODB_URI=mongodb+srv://onlytamilan6_db_user:08-Aug-05@cluster0.irjjr71.mongodb.net/car_mindmap?retryWrites=true&w=majority&appName=Cluster0
```

### Application Configuration
```
PYTHON_VERSION=3.11.0
OUTPUT_DIR=/app/output
LOG_LEVEL=INFO
```

## render.yaml File

Create this file in your project root:

```yaml
services:
  - type: web
    name: mindmap-generator
    runtime: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: python app.py --interactive
    envVars:
      - key: MONGODB_URI
        value: mongodb+srv://onlytamilan6_db_user:08-Aug-05@cluster0.irjjr71.mongodb.net/car_mindmap?retryWrites=true&w=majority&appName=Cluster0
      - key: PYTHON_VERSION
        value: 3.11.0
      - key: OUTPUT_DIR
        value: /app/output
      - key: LOG_LEVEL
        value: INFO
```

## Alternative: Web Service for Render

Since the current app is interactive, let me create a web service version:

### web_app.py (Flask-based)
```python
"""
Flask Web Application for Mind Map Generator
Designed for Render deployment
"""

from flask import Flask, render_template, request, jsonify, send_file
import os
import sys
from datetime import datetime

# Add project directories to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'database'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'mindmap'))

from database.mongodb_connection import get_mongodb_connection
from database.mongodb_queries import CarMongoQueries
from mindmap.graph_builder import GraphBuilder
from mindmap.visualizer import MindMapVisualizer

app = Flask(__name__)

# Initialize components
mongodb_uri = os.getenv('MONGODB_URI')
if not mongodb_uri:
    raise ValueError("MONGODB_URI environment variable is required")

db_connection = get_mongodb_connection(mongodb_uri, "car_mindmap")
query_executor = CarMongoQueries(db_connection)
graph_builder = GraphBuilder()
visualizer = MindMapVisualizer("output")

@app.route('/')
def index():
    """Render main page."""
    return render_template('index.html')

@app.route('/api/generate', methods=['POST'])
def generate_mindmap():
    """API endpoint to generate mind map."""
    try:
        data = request.get_json()
        entity_name = data.get('entity', '')
        viz_type = data.get('viz_type', 'interactive')
        
        if not entity_name:
            return jsonify({'error': 'Entity name is required'}), 400
        
        # Generate mind map
        output_path = generate_mind_map_for_entity(entity_name, viz_type)
        
        if output_path:
            return jsonify({
                'success': True,
                'message': 'Mind map generated successfully',
                'output_files': {
                    'html': f'mindmap_{entity_name}.html',
                    'png': f'mindmap_{entity_name}.png',
                    'summary': f'summary_{entity_name}.txt'
                }
            })
        else:
            return jsonify({
                'success': False,
                'error': f'No data found for entity: {entity_name}'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Error generating mind map: {str(e)}'
        }), 500

@app.route('/api/search', methods=['GET'])
def search_cars():
    """API endpoint to search cars."""
    try:
        query = request.args.get('q', '')
        search_type = request.args.get('type', 'car')
        
        if not query:
            return jsonify({'error': 'Search query is required'}), 400
        
        # Perform search
        if search_type == 'car':
            results = query_executor.find_car_by_name(query)
        elif search_type == 'feature':
            results = query_executor.search_by_feature(query)
        elif search_type == 'spec':
            results = query_executor.search_by_specification(query)
        else:
            return jsonify({'error': 'Invalid search type'}), 400
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Search error: {str(e)}'
        }), 500

@app.route('/download/<filename>')
def download_file(filename):
    """Download generated files."""
    try:
        file_path = os.path.join('output', filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health')
def health_check():
    """Health check endpoint."""
    try:
        # Test database connection
        if db_connection.test_connection():
            return jsonify({
                'status': 'healthy',
                'timestamp': datetime.now().isoformat(),
                'database': 'connected'
            })
        else:
            return jsonify({
                'status': 'unhealthy',
                'timestamp': datetime.now().isoformat(),
                'database': 'disconnected'
            }), 503
    except Exception as e:
        return jsonify({
            'status': 'error',
            'timestamp': datetime.now().isoformat(),
            'error': str(e)
        }), 500

def generate_mind_map_for_entity(entity_name: str, viz_type: str) -> str:
    """Generate mind map for a given entity."""
    try:
        # Get complete car data
        car_data = query_executor.get_complete_car_data(entity_name)
        
        if not car_data:
            return ""
        
        # Build graph
        graph = graph_builder.create_mind_map_graph(car_data, entity_name)
        
        if graph.number_of_nodes() == 0:
            return ""
        
        # Generate visualization
        title = f"Mind Map: {car_data['car']['name']} {car_data['car']['model']}"
        
        output_files = []
        
        if viz_type in ['interactive', 'both']:
            html_path = visualizer.visualize_with_pyvis(
                graph, title,
                save_path=os.path.join('output', f"mindmap_{entity_name}.html"),
                open_browser=False
            )
            output_files.append(html_path)
        
        if viz_type in ['static', 'both']:
            png_path = visualizer.visualize_with_matplotlib(
                graph, title,
                save_path=os.path.join('output', f"mindmap_{entity_name}.png"),
                show=False
            )
            output_files.append(png_path)
        
        # Export summary
        summary_path = visualizer.export_graph_summary(
            graph,
            os.path.join('output', f"summary_{entity_name}.txt")
        )
        output_files.append(summary_path)
        
        return output_files[0] if output_files else ""
        
    except Exception as e:
        print(f"Error generating mind map: {e}")
        return ""

if __name__ == '__main__':
    # Ensure output directory exists
    os.makedirs('output', exist_ok=True)
    
    # Set up sample data if needed
    if not db_connection.find_documents('companies'):
        print("Setting up sample data...")
        query_executor.setup_sample_data()
    
    app.run(debug=False, host='0.0.0.0', port=int(os.getenv('PORT', 5000)))
```

### templates/index.html
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mind Map Generator - Car Database</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            flex-direction: column;
        }
        
        .container {
            flex: 1;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }
        
        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .header p {
            font-size: 1.1rem;
            opacity: 0.9;
        }
        
        .main-content {
            background: white;
            border-radius: 15px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        
        .search-section {
            margin-bottom: 30px;
        }
        
        .search-form {
            display: flex;
            gap: 15px;
            margin-bottom: 20px;
        }
        
        .input-group {
            flex: 1;
        }
        
        .input-group label {
            display: block;
            margin-bottom: 5px;
            font-weight: 600;
            color: #333;
        }
        
        .input-group input, .input-group select {
            width: 100%;
            padding: 12px;
            border: 2px solid #e1e5e9;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s;
        }
        
        .input-group input:focus, .input-group select:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .btn {
            background: linear-gradient(45deg, #667eea, #764ba2);
            color: white;
            border: none;
            padding: 12px 25px;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s;
        }
        
        .btn:hover {
            transform: translateY(-2px);
        }
        
        .btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        
        .results {
            margin-top: 20px;
        }
        
        .result-item {
            background: #f8f9fa;
            border-left: 4px solid #667eea;
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 0 8px 8px 0;
        }
        
        .loading {
            text-align: center;
            padding: 20px;
            color: #666;
        }
        
        .error {
            background: #fee;
            border-left: 4px solid #e53e3e;
            color: #e53e3e;
            padding: 15px;
            border-radius: 0 8px 8px 0;
        }
        
        .success {
            background: #d4edda;
            border-left: 4px solid #28a745;
            color: #155724;
            padding: 15px;
            border-radius: 0 8px 8px 0;
        }
        
        .download-links {
            margin-top: 15px;
        }
        
        .download-links a {
            display: inline-block;
            margin-right: 15px;
            color: #667eea;
            text-decoration: none;
            font-weight: 600;
        }
        
        .download-links a:hover {
            text-decoration: underline;
        }
        
        .status {
            margin-top: 20px;
            padding: 10px;
            border-radius: 8px;
            text-align: center;
        }
        
        .status.healthy {
            background: #d4edda;
            color: #155724;
        }
        
        .status.unhealthy {
            background: #fee;
            color: #e53e3e;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🧠 Mind Map Generator</h1>
            <p>Interactive visualization of car database relationships</p>
        </div>
        
        <div class="main-content">
            <div class="search-section">
                <h2>Generate Mind Map</h2>
                <form class="search-form" id="mindmapForm">
                    <div class="input-group">
                        <label for="entity">Car Name / Feature / Specification:</label>
                        <input type="text" id="entity" name="entity" placeholder="e.g., Swift, Airbag, Engine" required>
                    </div>
                    
                    <div class="input-group">
                        <label for="vizType">Visualization Type:</label>
                        <select id="vizType" name="vizType">
                            <option value="interactive">Interactive HTML</option>
                            <option value="static">Static PNG</option>
                            <option value="both">Both Formats</option>
                        </select>
                    </div>
                    
                    <button type="submit" class="btn" id="generateBtn">
                        Generate Mind Map
                    </button>
                </form>
                
                <div id="results" class="results"></div>
            </div>
            
            <div id="status" class="status">
                Checking system status...
            </div>
        </div>
    </div>
    
    <script>
        // Check system health on load
        fetch('/api/health')
            .then(response => response.json())
            .then(data => {
                const statusEl = document.getElementById('status');
                if (data.status === 'healthy') {
                    statusEl.className = 'status healthy';
                    statusEl.innerHTML = '🟢 System Status: All systems operational';
                } else {
                    statusEl.className = 'status unhealthy';
                    statusEl.innerHTML = '🔴 System Status: Database connection issues';
                }
            })
            .catch(error => {
                const statusEl = document.getElementById('status');
                statusEl.className = 'status unhealthy';
                statusEl.innerHTML = '🔴 System Status: Unable to connect to services';
            });
        
        // Handle form submission
        document.getElementById('mindmapForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const entity = document.getElementById('entity').value;
            const vizType = document.getElementById('vizType').value;
            const resultsEl = document.getElementById('results');
            const generateBtn = document.getElementById('generateBtn');
            
            if (!entity.trim()) {
                resultsEl.innerHTML = '<div class="error">Please enter a car name, feature, or specification.</div>';
                return;
            }
            
            // Show loading state
            generateBtn.disabled = true;
            generateBtn.textContent = 'Generating...';
            resultsEl.innerHTML = '<div class="loading">🔄 Generating mind map...</div>';
            
            try {
                const response = await fetch('/api/generate', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        entity: entity,
                        viz_type: vizType
                    })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    let html = '<div class="success">';
                    html += '<h3>✅ Mind Map Generated Successfully!</h3>';
                    html += '<p><strong>Entity:</strong> ' + entity + '</p>';
                    
                    if (data.output_files) {
                        html += '<div class="download-links">';
                        html += '<h4>📥 Download Files:</h4>';
                        
                        if (data.output_files.html) {
                            html += '<a href="/download/' + data.output_files.html + '" target="_blank">🌐 Interactive HTML</a>';
                        }
                        if (data.output_files.png) {
                            html += '<a href="/download/' + data.output_files.png + '" target="_blank">🖼️ Static PNG</a>';
                        }
                        if (data.output_files.summary) {
                            html += '<a href="/download/' + data.output_files.summary + '" target="_blank">📄 Summary</a>';
                        }
                        
                        html += '</div>';
                    }
                    
                    html += '</div>';
                    resultsEl.innerHTML = html;
                } else {
                    resultsEl.innerHTML = '<div class="error">' + data.error + '</div>';
                }
            } catch (error) {
                resultsEl.innerHTML = '<div class="error">Error generating mind map: ' + error.message + '</div>';
            } finally {
                generateBtn.disabled = false;
                generateBtn.textContent = 'Generate Mind Map';
            }
        });
    </script>
</body>
</html>
```

### Updated requirements.txt for Render
```txt
mysql-connector-python==8.2.0
networkx==3.2.1
matplotlib==3.8.2
pyvis==0.3.2
numpy==1.26.2
seaborn==0.13.0
pymongo==4.6.0
python-dotenv==1.0.0
flask==3.0.0
gunicorn==21.2.0
```

### Updated render.yaml for Web Service
```yaml
services:
  - type: web
    name: mindmap-generator
    runtime: python
    plan: free
    buildCommand: pip install -r requirements.txt
    startCommand: gunicorn web_app:app
    envVars:
      - key: MONGODB_URI
        value: mongodb+srv://onlytamilan6_db_user:08-Aug-05@cluster0.irjjr71.mongodb.net/car_mindmap?retryWrites=true&w=majority&appName=Cluster0
      - key: PYTHON_VERSION
        value: 3.11.0
      - key: PORT
        value: 10000
    autoDeploy: true
```

## Deployment Steps to Render

### Option 1: Using Render Dashboard (Recommended)

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Add Render deployment files"
   git push origin main
   ```

2. **Create Render Service**
   - Go to [render.com](https://render.com)
   - Click "New +"
   - Select "Web Service"
   - Connect your GitHub repository
   - Configure build settings:
     - Runtime: Python
     - Build Command: `pip install -r requirements.txt`
     - Start Command: `gunicorn web_app:app`
     - Auto-Deploy: Yes

3. **Set Environment Variables**
   In your Render service dashboard:
   - Go to "Environment" tab
   - Add `MONGODB_URI` with your MongoDB connection string
   - Add any other required variables

### Option 2: Using Render CLI

1. **Install Render CLI**
   ```bash
   npm install -g render-cli
   ```

2. **Deploy**
   ```bash
   render deploy
   ```

## Required Environment Variables Summary

| Variable | Required | Description |
|----------|-----------|-------------|
| `MONGODB_URI` | Yes | Your MongoDB connection string |
| `PYTHON_VERSION` | No | Python version (default: 3.11.0) |
| `PORT` | No | Port for web service (default: 10000) |
| `LOG_LEVEL` | No | Logging level (default: INFO) |

## Testing Your Deployment

Once deployed, you can test:

1. **Health Check**: `https://your-app.onrender.com/api/health`
2. **Main Interface**: `https://your-app.onrender.com`
3. **API Test**: 
   ```bash
   curl -X POST https://your-app.onrender.com/api/generate \
     -H "Content-Type: application/json" \
     -d '{"entity":"Swift","viz_type":"interactive"}'
   ```

## Troubleshooting Render Deployment

### Common Issues

1. **Build Fails**
   - Check `requirements.txt` has correct versions
   - Ensure all files are pushed to GitHub

2. **Database Connection Issues**
   - Verify `MONGODB_URI` is correct
   - Check MongoDB Atlas IP whitelist includes Render's IP

3. **Application Crashes**
   - Check Render logs in dashboard
   - Ensure all environment variables are set

4. **Static Files Not Loading**
   - Ensure Flask templates folder exists
   - Check file paths in templates

Your Mind Map Generator is now ready for Render deployment! 🚀
