import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

def elbow_silhouette_analysis(X: np.ndarray, k_range: list) -> dict:
    """Computes inertia and Silhouette scores for KMeans across a range of clusters."""
    inertias = []
    silhouettes = []
    
    # Scale data
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    for k in k_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X_scaled)
        inertias.append(float(kmeans.inertia_))
        
        if len(np.unique(labels)) > 1:
            score = silhouette_score(X_scaled, labels)
            silhouettes.append(float(score))
        else:
            silhouettes.append(0.0)
            
    return {
        "k_values": k_range,
        "inertia": inertias,
        "silhouette_scores": silhouettes
    }

def compare_kmeans_dbscan(X: np.ndarray, k: int = 3, eps: float = 0.5, min_samples: int = 5) -> dict:
    """Compares KMeans and DBSCAN clustering performance."""
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # KMeans
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    km_labels = kmeans.fit_predict(X_scaled)
    km_sil = float(silhouette_score(X_scaled, km_labels)) if len(np.unique(km_labels)) > 1 else 0.0
    
    # DBSCAN
    dbscan = DBSCAN(eps=eps, min_samples=min_samples)
    db_labels = dbscan.fit_predict(X_scaled)
    db_sil = float(silhouette_score(X_scaled, db_labels)) if len(np.unique(db_labels)) > 1 else 0.0
    
    noise_count = int(sum(db_labels == -1))
    
    return {
        "kmeans_silhouette": km_sil,
        "dbscan_silhouette": db_sil,
        "dbscan_noise_points": noise_count,
        "total_points": len(X)
    }
