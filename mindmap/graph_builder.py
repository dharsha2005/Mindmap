"""
Graph Builder Module
Converts database query results into NetworkX graph structures for mind mapping.
"""

import networkx as nx
from typing import Dict, Any, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class GraphBuilder:
    """Builds NetworkX graphs from database data for mind map visualization."""
    
    # Node types for different entities
    NODE_TYPES = {
        'car': '#FF6B6B',      # Red
        'company': '#4ECDC4',   # Teal
        'feature': '#45B7D1',   # Blue
        'specification': '#96CEB4',  # Green
        'root': '#FFD93D'       # Yellow
    }
    
    def __init__(self):
        """Initialize graph builder."""
        self.graph = nx.DiGraph()
        self.node_counter = 0
    
    def create_mind_map_graph(self, car_data: Dict[str, Any], search_term: str) -> nx.DiGraph:
        """
        Create a complete mind map graph from car data.
        
        Args:
            car_data: Complete car data from database
            search_term: The original search term
            
        Returns:
            NetworkX DiGraph representing the mind map
        """
        self.graph = nx.DiGraph()
        self.node_counter = 0
        
        if not car_data or 'car' not in car_data:
            logger.warning("No car data provided for graph building")
            return self.graph
        
        car = car_data['car']
        
        # Create root node (search term)
        root_id = self._add_node('root', f"Search: {search_term}", is_root=True)
        
        # Create main car node
        car_label = f"{car['name']} {car['model']} ({car['year']})"
        car_id = self._add_node('car', car_label, 
                               price=car['price'], 
                               car_id=car['id'])
        
        # Connect root to car
        self.graph.add_edge(root_id, car_id, relationship='search_result')
        
        # Add company node and connection
        if car.get('company_name'):
            company_id = self._add_node('company', car['company_name'],
                                       company_id=car['company_id'],
                                       country=car.get('country', ''))
            self.graph.add_edge(car_id, company_id, relationship='made_by')
        
        # Add features
        features = car_data.get('features', [])
        for feature in features:
            feature_label = f"{feature['name']}: {feature.get('value', 'N/A')}"
            feature_id = self._add_node('feature', feature_label,
                                       feature_id=feature['id'],
                                       description=feature.get('description', ''))
            self.graph.add_edge(car_id, feature_id, relationship='has_feature')
        
        # Add specifications
        specifications = car_data.get('specifications', [])
        for spec in specifications:
            spec_label = f"{spec['name']}: {spec.get('value', 'N/A')} {spec.get('unit', '')}"
            spec_id = self._add_node('specification', spec_label,
                                   spec_id=spec['id'],
                                   unit=spec.get('unit', ''))
            self.graph.add_edge(car_id, spec_id, relationship='has_specification')
        
        # Add related cars (same company)
        related_cars = car_data.get('related_cars', [])
        for related_car in related_cars[:5]:  # Limit to 5 related cars to avoid clutter
            related_label = f"{related_car['name']} {related_car['model']} ({related_car['year']})"
            related_id = self._add_node('car', related_label,
                                       price=related_car['price'],
                                       car_id=related_car['id'])
            self.graph.add_edge(company_id, related_id, relationship='also_makes')
        
        logger.info(f"Built mind map graph with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges")
        return self.graph
    
    def create_comparison_graph(self, cars_data: List[Dict[str, Any]], comparison_type: str = 'feature') -> nx.DiGraph:
        """
        Create a comparison graph for multiple cars.
        
        Args:
            cars_data: List of car data dictionaries
            comparison_type: Type of comparison ('feature', 'specification', 'company')
            
        Returns:
            NetworkX DiGraph representing the comparison
        """
        self.graph = nx.DiGraph()
        self.node_counter = 0
        
        if not cars_data:
            return self.graph
        
        # Create root node
        root_id = self._add_node('root', f"Car Comparison ({comparison_type})", is_root=True)
        
        # Add car nodes
        car_nodes = []
        for i, car_data in enumerate(cars_data):
            car = car_data['car']
            car_label = f"{car['name']} {car['model']} ({car['year']})"
            car_id = self._add_node('car', car_label,
                                   price=car['price'],
                                   car_id=car['id'])
            car_nodes.append(car_id)
            self.graph.add_edge(root_id, car_id, relationship='compares')
        
        # Add comparison nodes based on type
        if comparison_type == 'feature':
            self._add_feature_comparisons(cars_data, car_nodes)
        elif comparison_type == 'specification':
            self._add_specification_comparisons(cars_data, car_nodes)
        elif comparison_type == 'company':
            self._add_company_comparisons(cars_data, car_nodes)
        
        return self.graph
    
    def _add_feature_comparisons(self, cars_data: List[Dict[str, Any]], car_nodes: List[int]) -> None:
        """Add feature comparison nodes to the graph."""
        # Collect all unique features
        all_features = {}
        for car_data in cars_data:
            for feature in car_data.get('features', []):
                feature_name = feature['name']
                if feature_name not in all_features:
                    all_features[feature_name] = []
                all_features[feature_name].append({
                    'car_id': car_data['car']['id'],
                    'value': feature.get('value', 'N/A')
                })
        
        # Add feature nodes and connections
        for feature_name, feature_values in all_features.items():
            feature_id = self._add_node('feature', feature_name, is_comparison=True)
            
            for i, car_data in enumerate(cars_data):
                car_id = car_data['car']['id']
                matching_value = next((fv['value'] for fv in feature_values if fv['car_id'] == car_id), 'N/A')
                
                # Create value node
                value_label = f"{matching_value}"
                value_id = self._add_node('feature_value', value_label)
                
                # Connect car to feature value to feature
                self.graph.add_edge(car_nodes[i], value_id, relationship='has')
                self.graph.add_edge(value_id, feature_id, relationship='is_value_of')
    
    def _add_specification_comparisons(self, cars_data: List[Dict[str, Any]], car_nodes: List[int]) -> None:
        """Add specification comparison nodes to the graph."""
        # Collect all unique specifications
        all_specs = {}
        for car_data in cars_data:
            for spec in car_data.get('specifications', []):
                spec_name = spec['name']
                if spec_name not in all_specs:
                    all_specs[spec_name] = {'unit': spec.get('unit', ''), 'values': []}
                all_specs[spec_name]['values'].append({
                    'car_id': car_data['car']['id'],
                    'value': spec.get('value', 'N/A')
                })
        
        # Add specification nodes and connections
        for spec_name, spec_data in all_specs.items():
            spec_id = self._add_node('specification', f"{spec_name} ({spec_data['unit']})", is_comparison=True)
            
            for i, car_data in enumerate(cars_data):
                car_id = car_data['car']['id']
                matching_value = next((sv['value'] for sv in spec_data['values'] if sv['car_id'] == car_id), 'N/A')
                
                # Create value node
                value_label = f"{matching_value}"
                value_id = self._add_node('spec_value', value_label)
                
                # Connect car to spec value to specification
                self.graph.add_edge(car_nodes[i], value_id, relationship='has')
                self.graph.add_edge(value_id, spec_id, relationship='is_value_of')
    
    def _add_company_comparisons(self, cars_data: List[Dict[str, Any]], car_nodes: List[int]) -> None:
        """Add company comparison nodes to the graph."""
        companies = {}
        for i, car_data in enumerate(cars_data):
            car = car_data['car']
            company_name = car.get('company_name', 'Unknown')
            
            if company_name not in companies:
                company_id = self._add_node('company', company_name,
                                           company_id=car.get('company_id'),
                                           country=car.get('country', ''))
                companies[company_name] = company_id
            
            # Connect car to company
            self.graph.add_edge(car_nodes[i], companies[company_name], relationship='made_by')
    
    def _add_node(self, node_type: str, label: str, **kwargs) -> int:
        """
        Add a node to the graph with proper attributes.
        
        Args:
            node_type: Type of node (car, company, feature, etc.)
            label: Display label for the node
            **kwargs: Additional node attributes
            
        Returns:
            Node ID
        """
        node_id = self.node_counter
        self.node_counter += 1
        
        # Base attributes
        attributes = {
            'type': node_type,
            'label': label,
            'color': self.NODE_TYPES.get(node_type, '#CCCCCC'),
            'size': self._get_node_size(node_type, kwargs.get('is_root', False), kwargs.get('is_comparison', False))
        }
        
        # Add additional attributes
        attributes.update(kwargs)
        
        self.graph.add_node(node_id, **attributes)
        return node_id
    
    def _get_node_size(self, node_type: str, is_root: bool = False, is_comparison: bool = False) -> int:
        """
        Get appropriate node size based on type and role.
        
        Args:
            node_type: Type of node
            is_root: Whether this is a root node
            is_comparison: Whether this is a comparison node
            
        Returns:
            Node size
        """
        if is_root:
            return 3000
        elif is_comparison:
            return 2000
        elif node_type == 'car':
            return 2500
        elif node_type == 'company':
            return 2000
        else:
            return 1500
    
    def get_graph_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the built graph.
        
        Returns:
            Dictionary containing graph statistics
        """
        if not self.graph:
            return {'nodes': 0, 'edges': 0, 'node_types': {}}
        
        node_types = {}
        for node, data in self.graph.nodes(data=True):
            node_type = data.get('type', 'unknown')
            node_types[node_type] = node_types.get(node_type, 0) + 1
        
        return {
            'nodes': self.graph.number_of_nodes(),
            'edges': self.graph.number_of_edges(),
            'node_types': node_types,
            'is_directed': self.graph.is_directed(),
            'density': nx.density(self.graph) if self.graph.number_of_nodes() > 1 else 0
        }
    
    def export_graph_data(self) -> Dict[str, Any]:
        """
        Export graph data for external visualization.
        
        Returns:
            Dictionary containing nodes and edges data
        """
        nodes = []
        edges = []
        
        for node, data in self.graph.nodes(data=True):
            nodes.append({
                'id': node,
                'label': data.get('label', ''),
                'type': data.get('type', ''),
                'color': data.get('color', '#CCCCCC'),
                'size': data.get('size', 1000)
            })
        
        for source, target, data in self.graph.edges(data=True):
            edges.append({
                'source': source,
                'target': target,
                'relationship': data.get('relationship', 'related')
            })
        
        return {
            'nodes': nodes,
            'edges': edges,
            'statistics': self.get_graph_statistics()
        }
