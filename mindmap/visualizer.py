"""
Visualizer Module
Renders mind map graphs using Matplotlib and Pyvis for interactive visualization.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
import networkx as nx
from pyvis.network import Network
import numpy as np
from typing import Dict, Any, Optional, List
import logging
import os

logger = logging.getLogger(__name__)


class MindMapVisualizer:
    """Visualizes mind map graphs using multiple rendering backends."""
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize visualizer.
        
        Args:
            output_dir: Directory to save output files
        """
        self.output_dir = output_dir
        self._ensure_output_dir()
        
        # Matplotlib configuration
        plt.style.use('seaborn-v0_8' if 'seaborn-v0_8' in plt.style.available else 'default')
        
        # Node type colors for consistent visualization
        self.colors = {
            'car': '#FF6B6B',      # Red
            'company': '#4ECDC4',   # Teal
            'feature': '#45B7D1',   # Blue
            'specification': '#96CEB4',  # Green
            'root': '#FFD93D',      # Yellow
            'feature_value': '#87CEEB',  # Sky blue
            'spec_value': '#98FB98',   # Pale green
            'unknown': '#CCCCCC'     # Gray
        }
    
    def _ensure_output_dir(self) -> None:
        """Ensure output directory exists."""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
            logger.info(f"Created output directory: {self.output_dir}")
    
    def visualize_with_matplotlib(self, graph: nx.DiGraph, title: str = "Mind Map", 
                                 save_path: Optional[str] = None, show: bool = True) -> str:
        """
        Visualize graph using Matplotlib.
        
        Args:
            graph: NetworkX graph to visualize
            title: Graph title
            save_path: Path to save the image (optional)
            show: Whether to display the plot
            
        Returns:
            Path to saved file
        """
        if graph.number_of_nodes() == 0:
            logger.warning("Empty graph provided for visualization")
            return ""
        
        # Create figure and axis
        fig, ax = plt.subplots(1, 1, figsize=(16, 12))
        ax.set_title(title, fontsize=20, fontweight='bold', pad=20)
        
        # Choose layout based on graph size
        if graph.number_of_nodes() <= 20:
            pos = nx.spring_layout(graph, k=3, iterations=50, seed=42)
        else:
            pos = nx.spring_layout(graph, k=2, iterations=30, seed=42)
        
        # Draw edges
        nx.draw_networkx_edges(graph, pos, ax=ax, 
                             edge_color='gray', 
                             width=1.5, 
                             alpha=0.6,
                             arrows=True,
                             arrowsize=20,
                             arrowstyle='->')
        
        # Prepare node data
        node_colors = []
        node_sizes = []
        node_labels = {}
        
        for node, data in graph.nodes(data=True):
            node_type = data.get('type', 'unknown')
            node_colors.append(self.colors.get(node_type, self.colors['unknown']))
            node_sizes.append(data.get('size', 1000) / 100)  # Scale down for matplotlib
            node_labels[node] = data.get('label', str(node))
        
        # Draw nodes
        nx.draw_networkx_nodes(graph, pos, ax=ax,
                             node_color=node_colors,
                             node_size=node_sizes,
                             alpha=0.8,
                             edgecolors='black',
                             linewidths=2)
        
        # Draw labels
        nx.draw_networkx_labels(graph, pos, ax=ax,
                               labels=node_labels,
                               font_size=10,
                               font_weight='bold',
                               bbox=dict(facecolor='white', alpha=0.7, edgecolor='none', pad=2))
        
        # Add legend
        self._add_matplotlib_legend(ax)
        
        # Remove axes
        ax.axis('off')
        
        # Save plot
        if save_path is None:
            save_path = os.path.join(self.output_dir, "mindmap_matplotlib.png")
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        
        if show:
            plt.show()
        else:
            plt.close()
        
        logger.info(f"Matplotlib visualization saved to: {save_path}")
        return save_path
    
    def visualize_with_pyvis(self, graph: nx.DiGraph, title: str = "Mind Map",
                           save_path: Optional[str] = None, open_browser: bool = True) -> str:
        """
        Visualize graph using Pyvis for interactive HTML.
        
        Args:
            graph: NetworkX graph to visualize
            title: Graph title
            save_path: Path to save the HTML file (optional)
            open_browser: Whether to open the visualization in browser
            
        Returns:
            Path to saved HTML file
        """
        if graph.number_of_nodes() == 0:
            logger.warning("Empty graph provided for visualization")
            return ""
        
        # Create Pyvis network with elegant dark theme and boxed nodes
        nt = Network(
            height="750px",
            width="100%",
            bgcolor="#0f172a",          # Slate/dark background
            font_color="#e5e7eb",       # Light text
            directed=True,
            notebook=False
        )
        
        # Set physics options for better layout
        nt.set_options("""
        var options = {
          "physics": {
            "enabled": true,
            "stabilization": {"iterations": 150},
            "barnesHut": {
              "gravitationalConstant": -9000,
              "centralGravity": 0.35,
              "springLength": 120,
              "springConstant": 0.03,
              "damping": 0.12
            }
          },
          "nodes": {
            "shape": "box",
            "borderWidth": 1,
            "borderWidthSelected": 2,
            "color": {
              "border": "#0f172a",
              "background": "#1e293b",
              "highlight": {
                "border": "#38bdf8",
                "background": "#0f172a"
              }
            },
            "font": {
              "size": 16,
              "color": "#e5e7eb",
              "face": "Segoe UI",
              "multi": "html"
            },
            "margin": 10,
            "shadow": {
              "enabled": true,
              "color": "rgba(15,23,42,0.6)",
              "size": 10,
              "x": 0,
              "y": 4
            }
          },
          "edges": {
            "width": 1.5,
            "color": {
              "color": "#64748b",
              "highlight": "#e5e7eb"
            },
            "smooth": {
              "type": "cubicBezier",
              "roundness": 0.25
            }
          },
          "interaction": {
            "hover": true,
            "tooltipDelay": 150,
            "zoomView": true,
            "dragView": true,
            "multiselect": true,
            "navigationButtons": true,
            "keyboard": {
              "enabled": true,
              "bindToWindow": true
            }
          },
          "layout": {
            "improvedLayout": true
          }
        }
        """)
        
        # Add nodes with attributes
        for node, data in graph.nodes(data=True):
            node_type = data.get('type', 'unknown')
            color = self.colors.get(node_type, self.colors['unknown'])
            size = data.get('size', 1000) / 8  # Slightly larger boxes
            
            # Create title for hover
            title_parts = [f"Type: {node_type.title()}"]
            for key, value in data.items():
                if key not in ['type', 'label', 'color', 'size'] and value:
                    title_parts.append(f"{key.title()}: {value}")
            
            nt.add_node(
                node,
                label=data.get('label', str(node)),
                color={
                    "background": "#1e293b",
                    "border": color,
                    "highlight": {
                        "background": "#0f172a",
                        "border": color
                    }
                },
                size=size,
                shape="box",
                title="<br/>".join(title_parts),
                font={"size": 14, "color": "#e5e7eb", "face": "Segoe UI"},
                borderWidth=2
            )
        
        # Add edges with labels
        for source, target, data in graph.edges(data=True):
            relationship = data.get('relationship', 'related')
            nt.add_edge(source, target,
                       title=relationship,
                       label=relationship if graph.number_of_edges() <= 10 else "",
                       font={"size": 10, "align": "middle"},
                       color={"color": "#666666", "highlight": "#000000"})
        
        # Save HTML file
        if save_path is None:
            save_path = os.path.join(self.output_dir, "mindmap_interactive.html")
        
        nt.save_graph(save_path)
        logger.info(f"Pyvis visualization saved to: {save_path}")

        # Enhance HTML with step-by-step reveal animation
        try:
            self._inject_step_animation(save_path)
            logger.info("Injected step-by-step reveal animation into visualization HTML")
        except Exception as e:
            logger.warning(f"Could not inject step animation script: {e}")
        
        # Open in browser if requested
        if open_browser:
            try:
                import webbrowser
                webbrowser.open(f"file://{os.path.abspath(save_path)}")
                logger.info("Opened visualization in default browser")
            except Exception as e:
                logger.warning(f"Could not open browser: {e}")
        
        return save_path
    
    def create_comparison_visualization(self, graphs: List[nx.DiGraph], 
                                     titles: List[str], 
                                     output_format: str = "html") -> str:
        """
        Create a side-by-side comparison of multiple graphs.
        
        Args:
            graphs: List of NetworkX graphs
            titles: List of graph titles
            output_format: Output format ('html' or 'png')
            
        Returns:
            Path to saved comparison file
        """
        if not graphs or len(graphs) != len(titles):
            logger.error("Invalid input for comparison visualization")
            return ""
        
        if output_format.lower() == "html":
            return self._create_html_comparison(graphs, titles)
        else:
            return self._create_png_comparison(graphs, titles)
    
    def _create_html_comparison(self, graphs: List[nx.DiGraph], titles: List[str]) -> str:
        """Create HTML comparison visualization."""
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Mind Map Comparison</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                .container {{ display: flex; flex-wrap: wrap; gap: 20px; }}
                .graph-container {{ flex: 1; min-width: 45%; border: 1px solid #ddd; padding: 10px; }}
                h2 {{ text-align: center; color: #333; }}
                iframe {{ width: 100%; height: 600px; border: none; }}
            </style>
        </head>
        <body>
            <h1>Mind Map Comparison</h1>
            <div class="container">
        """
        
        # Generate individual HTML files and embed them
        for i, (graph, title) in enumerate(zip(graphs, titles)):
            individual_path = os.path.join(self.output_dir, f"comparison_{i}.html")
            self.visualize_with_pyvis(graph, title, individual_path, open_browser=False)
            
            html_content += f"""
                <div class="graph-container">
                    <h2>{title}</h2>
                    <iframe src="{os.path.basename(individual_path)}"></iframe>
                </div>
            """
        
        html_content += """
            </div>
        </body>
        </html>
        """
        
        comparison_path = os.path.join(self.output_dir, "comparison.html")
        with open(comparison_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML comparison saved to: {comparison_path}")
        return comparison_path
    
    def _create_png_comparison(self, graphs: List[nx.DiGraph], titles: List[str]) -> str:
        """Create PNG comparison visualization."""
        n_graphs = len(graphs)
        cols = min(2, n_graphs)
        rows = (n_graphs + cols - 1) // cols
        
        fig, axes = plt.subplots(rows, cols, figsize=(20, 10 * rows))
        if n_graphs == 1:
            axes = [axes]
        elif rows == 1:
            axes = axes.reshape(1, -1)
        
        for i, (graph, title) in enumerate(zip(graphs, titles)):
            row, col = i // cols, i % cols
            ax = axes[row, col] if rows > 1 else axes[col]
            
            if graph.number_of_nodes() > 0:
                pos = nx.spring_layout(graph, k=2, iterations=30, seed=42)
                
                # Draw edges
                nx.draw_networkx_edges(graph, pos, ax=ax, 
                                     edge_color='gray', width=1, alpha=0.6)
                
                # Draw nodes
                node_colors = [self.colors.get(data.get('type', 'unknown'), self.colors['unknown']) 
                             for _, data in graph.nodes(data=True)]
                node_sizes = [data.get('size', 1000) / 200 for _, data in graph.nodes(data=True)]
                
                nx.draw_networkx_nodes(graph, pos, ax=ax,
                                     node_color=node_colors,
                                     node_size=node_sizes,
                                     alpha=0.8)
                
                # Draw labels (only if not too many nodes)
                if graph.number_of_nodes() <= 15:
                    node_labels = {node: data.get('label', str(node)) 
                                 for node, data in graph.nodes(data=True)}
                    nx.draw_networkx_labels(graph, pos, ax=ax, labels=node_labels,
                                          font_size=8)
            
            ax.set_title(title, fontsize=14, fontweight='bold')
            ax.axis('off')
        
        # Hide unused subplots
        for i in range(n_graphs, rows * cols):
            row, col = i // cols, i % cols
            ax = axes[row, col] if rows > 1 else axes[col]
            ax.axis('off')
        
        plt.tight_layout()
        
        comparison_path = os.path.join(self.output_dir, "comparison.png")
        plt.savefig(comparison_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        logger.info(f"PNG comparison saved to: {comparison_path}")
        return comparison_path
    
    def _add_matplotlib_legend(self, ax) -> None:
        """Add legend to matplotlib plot."""
        legend_elements = []
        for node_type, color in self.colors.items():
            if node_type != 'unknown':
                legend_elements.append(patches.Patch(facecolor=color, 
                                                    label=node_type.title()))
        
        if legend_elements:
            ax.legend(handles=legend_elements, loc='upper right', 
                     bbox_to_anchor=(1.15, 1), fontsize=10)
    
    def export_graph_summary(self, graph: nx.DiGraph, output_path: Optional[str] = None) -> str:
        """
        Export graph summary as text file.
        
        Args:
            graph: NetworkX graph
            output_path: Path to save summary (optional)
            
        Returns:
            Path to saved summary file
        """
        if output_path is None:
            output_path = os.path.join(self.output_dir, "graph_summary.txt")
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write("Mind Map Graph Summary\n")
            f.write("=" * 50 + "\n\n")
            
            # Basic statistics
            f.write(f"Total Nodes: {graph.number_of_nodes()}\n")
            f.write(f"Total Edges: {graph.number_of_edges()}\n")
            f.write(f"Graph Type: {'Directed' if graph.is_directed() else 'Undirected'}\n")
            f.write(f"Density: {nx.density(graph):.4f}\n\n")
            
            # Node type distribution
            node_types = {}
            for _, data in graph.nodes(data=True):
                node_type = data.get('type', 'unknown')
                node_types[node_type] = node_types.get(node_type, 0) + 1
            
            f.write("Node Types:\n")
            for node_type, count in sorted(node_types.items()):
                f.write(f"  {node_type.title()}: {count}\n")
            
            f.write("\nNode Details:\n")
            f.write("-" * 50 + "\n")
            
            for node, data in graph.nodes(data=True):
                f.write(f"Node {node}:\n")
                for key, value in data.items():
                    f.write(f"  {key}: {value}\n")
                f.write("\n")
            
            f.write("Edge Details:\n")
            f.write("-" * 50 + "\n")
            
            for source, target, data in graph.edges(data=True):
                f.write(f"Edge {source} -> {target}:\n")
                for key, value in data.items():
                    f.write(f"  {key}: {value}\n")
                f.write("\n")
        
        logger.info(f"Graph summary saved to: {output_path}")
        return output_path

    def _inject_step_animation(self, html_path: str) -> None:
        """
        Post-process the generated Pyvis HTML to add a level-by-level
        step animation that reveals the mind map progressively.
        """
        if not os.path.exists(html_path):
            return

        with open(html_path, "r", encoding="utf-8") as f:
            html = f.read()

        animation_script = """
<script type="text/javascript">
(function() {
  // Ensure network is available from Pyvis
  if (typeof network === "undefined" || !network.body || !network.body.data) {
    return;
  }

  const nodesDataSet = network.body.data.nodes;
  const edgesDataSet = network.body.data.edges;
  if (!nodesDataSet || !edgesDataSet) {
    return;
  }

  const allNodes = nodesDataSet.get();
  const allEdges = edgesDataSet.get();

  if (!allNodes.length) {
    return;
  }

  // Build adjacency list
  const neighbors = {};
  allNodes.forEach(n => {
    neighbors[n.id] = new Set();
  });
  allEdges.forEach(e => {
    if (!neighbors[e.from]) { neighbors[e.from] = new Set(); }
    if (!neighbors[e.to]) { neighbors[e.to] = new Set(); }
    neighbors[e.from].add(e.to);
    neighbors[e.to].add(e.from);
  });

  // Detect root nodes by title containing "Type: Root"
  const rootIds = allNodes
    .filter(n => (n.title || "").indexOf("Type: Root") !== -1)
    .map(n => n.id);

  if (!rootIds.length) {
    return;
  }

  // Hide everything initially
  nodesDataSet.update(allNodes.map(n => ({ id: n.id, hidden: true })));
  edgesDataSet.update(allEdges.map(e => ({ id: e.id, hidden: true })));

  // Build BFS levels starting from all roots
  const visited = new Set(rootIds);
  const levels = [];
  let frontier = rootIds.slice();

  if (frontier.length) {
    levels.push(frontier.slice());
  }

  while (frontier.length) {
    const next = [];
    frontier.forEach(id => {
      (neighbors[id] || []).forEach(nb => {
        if (!visited.has(nb)) {
          visited.add(nb);
          next.push(nb);
        }
      });
    });
    if (!next.length) {
      break;
    }
    levels.push(next);
    frontier = next;
  }

  function showLevel(levelIndex) {
    const levelNodeIds = levels[levelIndex] || [];
    if (!levelNodeIds.length) {
      return;
    }

    // Unhide nodes for this level
    const nodeUpdates = levelNodeIds.map(id => ({ id: id, hidden: false }));
    nodesDataSet.update(nodeUpdates);

    // Unhide edges whose endpoints are now both visible
    const visibleIds = new Set();
    nodesDataSet.get().forEach(n => {
      if (!n.hidden) {
        visibleIds.add(n.id);
      }
    });

    const edgeUpdates = [];
    edgesDataSet.get().forEach(e => {
      if (visibleIds.has(e.from) && visibleIds.has(e.to)) {
        edgeUpdates.push({ id: e.id, hidden: false });
      }
    });
    if (edgeUpdates.length) {
      edgesDataSet.update(edgeUpdates);
    }
  }

  const stepDelay = 1200; // ms between levels
  let currentLevel = 0;

  // Start after stabilization so motion feels smooth
  network.once("stabilizationIterationsDone", function () {
    showLevel(0);
    currentLevel = 1;

    function step() {
      if (currentLevel >= levels.length) {
        return;
      }
      showLevel(currentLevel);
      currentLevel += 1;
      if (currentLevel < levels.length) {
        setTimeout(step, stepDelay);
      }
    }

    setTimeout(step, stepDelay);
  });
})();
</script>
"""

        # Inject just before closing body tag to ensure network is defined
        insert_pos = html.lower().rfind("</body>")
        if insert_pos == -1:
            # Fallback: append at the end
            html += animation_script
        else:
            html = html[:insert_pos] + animation_script + html[insert_pos:]

        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)
