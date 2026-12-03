import networkx as nx
import utilities as utils
import graph_utilities as gutils
import statistics as stats

def summarize_graph_degree(graph):
    # NOTE: this is written with undirected graphs in mind
    node_degrees = [pair[1] for pair in nx.degree(graph)]
    return {
        "degree_mean": stats.mean(node_degrees),
        "degree_median": stats.median(node_degrees),
        "degree_variance": stats.variance(node_degrees)
    }


# Graph-level summary stats
graph_summary_stats = {

    # "edge_connectivity": None,
    # "node_connectivity": None
}

class GraphSummarizer(object):
    def __init__(self, graph:nx.Graph):
        self.graph = graph
        self.is_connected = nx.is_connected(graph)
        self.graph_summary_stats = {
            "density": lambda g: {"density": nx.density(g)},
            "degree": summarize_graph_degree,
            "girth": lambda g: {"girth": nx.girth(g)},
            "diameter": lambda g: {"diameter": nx.diameter(g) if self.is_connected else "none"},
            "radius": lambda g: {"radius": nx.radius(g) if self.is_connected else "none"},
            "num_bridges": lambda g: {"num_bridges": len(list(nx.bridges(g)))},
            "transitivity": lambda g: {"transitivity": nx.transitivity(g)},
            "is_connected": lambda g: {"is_connected": self.is_connected},
            "num_connected_components": lambda g: {"num_connected_components": nx.number_connected_components(g)}
        }

    def Summarize(self, properties:set):
        summary_info = {}
        for property in properties:
            # Is requested property valid?
            if not property in self.graph_summary_stats:
                print(f"Unknown graph summary property: {property}")
                continue
            summary_info.update(
                self.graph_summary_stats[property](self.graph)
            )
        return summary_info

def calc_graph_summary_properties(graph:nx.Graph, properties:set):
    """
    Calculate the given set of graph-level properties for the given graph.
    """
    summarizer = GraphSummarizer(graph)
    return summarizer.Summarize(properties)

