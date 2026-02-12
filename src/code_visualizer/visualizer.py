"""
Graph visualization helpers.

Provides utilities to export a dependency graph to HTML (with embedded
D3.js), Graphviz DOT, and JSON formats.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

import networkx as nx
from jinja2 import Environment, BaseLoader


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>CodeVisualizer Dependency Graph</title>
  <style>
    body { font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 0; }
    header { padding: 1rem 1.5rem; background: #111827; color: #e5e7eb; }
    main { padding: 1rem; }
    #graph { width: 100%; height: 80vh; border: 1px solid #e5e7eb; border-radius: 0.5rem; }
    .node circle { stroke: #ffffff; stroke-width: 1.5px; }
    .node text { font-size: 12px; pointer-events: none; }
    .link { stroke: #9ca3af; stroke-opacity: 0.6; }
  </style>
  <script src="https://d3js.org/d3.v7.min.js"></script>
</head>
<body>
  <header>
    <h1>CodeVisualizer Dependency Graph</h1>
    <p>{{ node_count }} nodes, {{ edge_count }} edges</p>
  </header>
  <main>
    <div id="graph"></div>
  </main>
  <script>
    const graphData = {{ graph_json | safe }};

    const width = document.getElementById("graph").clientWidth;
    const height = document.getElementById("graph").clientHeight;

    const svg = d3.select("#graph").append("svg")
      .attr("width", width)
      .attr("height", height);

    const color = d3.scaleOrdinal()
      .domain(["module", "class", "function"])
      .range(["#1d4ed8", "#0f766e", "#b91c1c"]);

    const simulation = d3.forceSimulation(graphData.nodes)
      .force("link", d3.forceLink(graphData.links).id(d => d.id).distance(80))
      .force("charge", d3.forceManyBody().strength(-300))
      .force("center", d3.forceCenter(width / 2, height / 2));

    const link = svg.append("g")
      .attr("stroke-width", 1.5)
      .selectAll("line")
      .data(graphData.links)
      .enter().append("line")
      .attr("class", "link");

    const node = svg.append("g")
      .selectAll("g")
      .data(graphData.nodes)
      .enter().append("g")
      .attr("class", "node")
      .call(d3.drag()
        .on("start", dragstarted)
        .on("drag", dragged)
        .on("end", dragended));

    node.append("circle")
      .attr("r", 6)
      .attr("fill", d => color(d.type));

    node.append("title")
      .text(d => d.id);

    node.append("text")
      .attr("x", 8)
      .attr("y", "0.31em")
      .text(d => d.label);

    simulation.on("tick", () => {
      link
        .attr("x1", d => d.source.x)
        .attr("y1", d => d.source.y)
        .attr("x2", d => d.target.x)
        .attr("y2", d => d.target.y);

      node.attr("transform", d => `translate(${d.x},${d.y})`);
    });

    function dragstarted(event) {
      if (!event.active) simulation.alphaTarget(0.3).restart();
      event.subject.fx = event.subject.x;
      event.subject.fy = event.subject.y;
    }

    function dragged(event) {
      event.subject.fx = event.x;
      event.subject.fy = event.y;
    }

    function dragended(event) {
      if (!event.active) simulation.alphaTarget(0);
      event.subject.fx = null;
      event.subject.fy = null;
    }
  </script>
</body>
</html>
"""


class GraphVisualizer:
    """Renders graphs in various formats."""

    def _to_json_data(self, graph: nx.DiGraph) -> Dict[str, List[Dict[str, Any]]]:
        nodes = []
        links = []

        for node_id, data in graph.nodes(data=True):
            nodes.append(
                {
                    "id": node_id,
                    "label": data.get("label", node_id),
                    "type": data.get("type", "module"),
                }
            )

        for source, target, data in graph.edges(data=True):
            links.append(
                {
                    "source": source,
                    "target": target,
                    "kind": data.get("kind", "unknown"),
                }
            )

        return {"nodes": nodes, "links": links}

    def to_json(self, graph: nx.DiGraph, path: Path) -> None:
        """Write graph to a JSON file."""
        data = self._to_json_data(graph)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def to_dot(self, graph: nx.DiGraph, path: Path) -> None:
        """Write a Graphviz DOT representation of the graph."""
        lines = ["digraph dependencies {"]

        for node_id, data in graph.nodes(data=True):
            label = data.get("label", node_id).replace('"', '\\"')
            lines.append(f'  "{node_id}" [label="{label}"];')

        for source, target, data in graph.edges(data=True):
            kind = data.get("kind", "rel")
            lines.append(f'  "{source}" -> "{target}" [label="{kind}"];')

        lines.append("}")
        path.write_text("\n".join(lines), encoding="utf-8")

    def to_html(self, graph: nx.DiGraph, path: Path) -> None:
        """Write an interactive HTML visualization with embedded D3.js."""
        env = Environment(loader=BaseLoader(), autoescape=True)
        template = env.from_string(HTML_TEMPLATE)

        graph_json = json.dumps(self._to_json_data(graph))
        html = template.render(
            graph_json=graph_json,
            node_count=graph.number_of_nodes(),
            edge_count=graph.number_of_edges(),
        )
        path.write_text(html, encoding="utf-8")

