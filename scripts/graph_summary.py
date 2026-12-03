import networkx as nx
import utilities as utils
import graph_utilities as gutils
import statistics as stats
import networkit as nk
import numpy as np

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
            "num_connected_components": lambda g: {"num_connected_components": nx.number_connected_components(g)},
            "degree_assortivity_coef": lambda g: {"degree_assortivity_coef": nx.degree_assortativity_coefficient(g)}
        }

    def Summarize(self, properties:set):
        summary_info = {}
        print(f"Summarizing graph properties: {properties}")
        for property in properties:
            # Is requested property valid?
            if not property in self.graph_summary_stats:
                print(f"Unknown graph summary property: {property}")
                continue
            print(f"  - calculating {property}... ", end="", flush=True)
            summary_info.update(
                self.graph_summary_stats[property](self.graph)
            )
            print(f"done", flush=True)
        return summary_info

class GraphSummarizerNetworKit(object):
    def __init__(self, nxgraph:nx.Graph):
        self.nxgraph = nxgraph
        self.nkgraph = nk.nxadapter.nx2nk(nxgraph)

        # self.is_connected = nx.is_connected(graph)
        # self.graph_summary_stats = {
        #     "density": lambda g: {"density": nx.density(g)},
        #     "degree": summarize_graph_degree,
        #     "girth": lambda g: {"girth": nx.girth(g)},
        #     "diameter": lambda g: {"diameter": nx.diameter(g) if self.is_connected else "none"},
        #     "radius": lambda g: {"radius": nx.radius(g) if self.is_connected else "none"},
        #     "num_bridges": lambda g: {"num_bridges": len(list(nx.bridges(g)))},
        #     "transitivity": lambda g: {"transitivity": nx.transitivity(g)},
        #     "is_connected": lambda g: {"is_connected": self.is_connected},
        #     "num_connected_components": lambda g: {"num_connected_components": nx.number_connected_components(g)},
        #     "degree_assortivity_coef": lambda g: {"degree_assortivity_coef": nx.degree_assortativity_coefficient(g)}
        # }

    def Summarize(self, properties:set):
        summary_info = {}
        print("Summarizing graph properties")
        # --- Components ---
        print("  - calculating graph components...", end="", flush=True)
        components = nk.components.ConnectedComponents(self.nkgraph)
        components.run()
        num_components = components.numberOfComponents()
        is_connected = num_components == 1
        summary_info["is_connected"] = is_connected
        summary_info["num_connected_components"] = num_components
        print("done", flush=True)
        # --- Degree ---
        print("  - calculating graph degree stats...", end="", flush=True)
        node_degrees = nk.centrality.DegreeCentrality(self.nkgraph).run().scores()
        summary_info["degree_mean"] = np.mean(node_degrees)
        summary_info["degree_median"] = np.median(node_degrees)
        summary_info["degree_variance"] = np.var(node_degrees)
        print("done", flush=True)
        # --- Diameter ---
        print("  - calculating graph diameter...", end="", flush=True)
        diam = nk.distance.Diameter(self.nkgraph, algo=nk.distance.DiameterAlgo.EXACT)
        diam.run()
        summary_info["diameter"] = diam.getDiameter()[0]
        print("done", flush=True)
        # --- Assortativity ---
        print("  - calculating graph assortativity...", end="", flush=True)
        # assort = nk.correlation.Assortativity(self.nkgraph, components.getPartition())
        # assort.run()
        # summary_info["assortativity_coefficient"] = assort.getCoefficient()
        summary_info["degree_assortativity_coefficient"] = nx.degree_assortativity_coefficient(self.nxgraph)
        print("done", flush=True)

        return summary_info

def calc_graph_summary_properties(graph:nx.Graph, properties:set):
    """
    Calculate the given set of graph-level properties for the given graph.
    """
    summarizer = GraphSummarizerNetworKit(graph)
    return summarizer.Summarize(properties)

