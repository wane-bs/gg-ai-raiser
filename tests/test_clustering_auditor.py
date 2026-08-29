import numpy as np
from src.analytics.clustering_auditor import elbow_silhouette_analysis, compare_kmeans_dbscan

def test_clustering():
    np.random.seed(42)
    X = np.random.rand(50, 2)
    
    elbow = elbow_silhouette_analysis(X, [2, 3])
    assert len(elbow["silhouette_scores"]) == 2
    
    comp = compare_kmeans_dbscan(X, k=3, eps=0.5, min_samples=3)
    assert "kmeans_silhouette" in comp
    assert "dbscan_silhouette" in comp
