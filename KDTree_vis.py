import pandas as pd
import folium
from pyproj import Transformer
import numpy as np

def plot_query_and_nearest_clean(results_csv, save_html="clean_map.html"):
    """
    Clean visualization: query points in one color, nearest neighbors in another.
    """
    
    print("=== CREATING CLEAN NEAREST NEIGHBOR VISUALIZATION ===")
    
    # Read results
    df = pd.read_csv(results_csv)
    print(f"✅ Loaded {len(df)} coordinate pairs")
    
    # Extract UTM32 coordinates
    query_utm32 = df[['query_1958_x_utm32', 'query_1958_y_utm32']].values
    nearest_utm32 = df[['nearest_geotis_x_utm32', 'nearest_geotis_y_utm32']].values
    distances = df['distance_meters'].values
    
    # Transform to WGS84 for mapping
    transformer = Transformer.from_crs("EPSG:25832", "EPSG:4326", always_xy=True)
    
    query_lons, query_lats = transformer.transform(query_utm32[:, 0], query_utm32[:, 1])
    nearest_lons, nearest_lats = transformer.transform(nearest_utm32[:, 0], nearest_utm32[:, 1])
    
    # Calculate map center
    all_lats = np.concatenate([query_lats, nearest_lats])
    all_lons = np.concatenate([query_lons, nearest_lons])
    center_lat, center_lon = np.mean(all_lats), np.mean(all_lons)
    
    # Create map
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=7,
        tiles='CartoDB Positron'
    )
    
    # Add all query points (1958 data) - RED
    print("🔴 Adding query points...")
    for i, (lat, lon) in enumerate(zip(query_lats, query_lons)):
        folium.CircleMarker(
            location=[lat, lon],
            radius=8,
            popup=f"1958 Site #{i+1}<br>Distance: {distances[i]:.0f}m",
            color='darkred',
            fillColor='red',
            fillOpacity=0.8,
            weight=2
        ).add_to(m)
    
    # Add all nearest neighbor points (GeotIS data) - BLUE  
    print("🔵 Adding nearest neighbor points...")
    for i, (lat, lon) in enumerate(zip(nearest_lats, nearest_lons)):
        folium.CircleMarker(
            location=[lat, lon],
            radius=6,
            popup=f"GeotIS Reference #{i+1}<br>Distance: {distances[i]:.0f}m",
            color='darkblue',
            fillColor='blue',
            fillOpacity=0.7,
            weight=2
        ).add_to(m)
    
    # Add connection lines
    print("📏 Adding connection lines...")
    for i in range(len(query_lats)):
        folium.PolyLine(
            locations=[[query_lats[i], query_lons[i]], [nearest_lats[i], nearest_lons[i]]],
            color='gray',
            weight=1,
            opacity=0.6
        ).add_to(m)
    
    # Add simple legend
    legend_html = '''
    <div style="position: fixed; 
                bottom: 50px; left: 50px; width: 200px; height: 90px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px">
    <p><b>Legend:</b><br>
    🔴 Your 1958 Data ({} points)<br>
    🔵 GeotIS Nearest Neighbors<br>
    ⚫ Lines show connections</p>
    </div>
    '''.format(len(df))
    
    m.get_root().html.add_child(folium.Element(legend_html))
    
    # Save map
    m.save(save_html)
    print(f"✅ Clean map saved as: {save_html}")
    
    return m

def plot_with_clusters(results_csv, save_html="clustered_map.html"):
    """
    Alternative visualization with point clustering for better overview.
    """
    
    print("=== CREATING CLUSTERED VISUALIZATION ===")
    
    df = pd.read_csv(results_csv)
    
    # Extract coordinates
    query_utm32 = df[['query_1958_x_utm32', 'query_1958_y_utm32']].values
    nearest_utm32 = df[['nearest_geotis_x_utm32', 'nearest_geotis_y_utm32']].values
    distances = df['distance_meters'].values
    
    # Transform to WGS84
    transformer = Transformer.from_crs("EPSG:25832", "EPSG:4326", always_xy=True)
    query_lons, query_lats = transformer.transform(query_utm32[:, 0], query_utm32[:, 1])
    nearest_lons, nearest_lats = transformer.transform(nearest_utm32[:, 0], nearest_utm32[:, 1])
    
    # Calculate center
    all_lats = np.concatenate([query_lats, nearest_lats])
    all_lons = np.concatenate([query_lons, nearest_lons])
    center_lat, center_lon = np.mean(all_lats), np.mean(all_lons)
    
    # Create map
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=6,
        tiles='OpenStreetMap'
    )
    
    # Create marker clusters
    from folium.plugins import MarkerCluster
    
    # Query points cluster (red)
    query_cluster = MarkerCluster(
        name='1958 Data Points',
        icon_create_function="""
        function(cluster) {
            return L.divIcon({
                html: '<div style="background-color: red; color: white; border-radius: 50%; width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; font-weight: bold;">' + cluster.getChildCount() + '</div>',
                iconSize: [30, 30]
            });
        }
        """
    ).add_to(m)
    
    # Nearest neighbors cluster (blue)
    nearest_cluster = MarkerCluster(
        name='GeotIS References',
        icon_create_function="""
        function(cluster) {
            return L.divIcon({
                html: '<div style="background-color: blue; color: white; border-radius: 50%; width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; font-weight: bold;">' + cluster.getChildCount() + '</div>',
                iconSize: [30, 30]
            });
        }
        """
    ).add_to(m)
    
    # Add query points to cluster
    for i, (lat, lon) in enumerate(zip(query_lats, query_lons)):
        folium.Marker(
            location=[lat, lon],
            popup=f"1958 Site #{i+1}<br>Distance to nearest: {distances[i]:.0f}m",
            icon=folium.Icon(color='red', icon='circle', prefix='fa')
        ).add_to(query_cluster)
    
    # Add nearest neighbor points to cluster
    for i, (lat, lon) in enumerate(zip(nearest_lats, nearest_lons)):
        folium.Marker(
            location=[lat, lon],
            popup=f"GeotIS Reference #{i+1}<br>Distance: {distances[i]:.0f}m",
            icon=folium.Icon(color='blue', icon='circle', prefix='fa')
        ).add_to(nearest_cluster)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    m.save(save_html)
    print(f"✅ Clustered map saved as: {save_html}")
    
    return m

def plot_distance_focused(results_csv, save_html="distance_map.html"):
    """
    Visualization focused on distance patterns.
    """
    
    print("=== CREATING DISTANCE-FOCUSED VISUALIZATION ===")
    
    df = pd.read_csv(results_csv)
    
    # Extract coordinates and distances
    query_utm32 = df[['query_1958_x_utm32', 'query_1958_y_utm32']].values
    nearest_utm32 = df[['nearest_geotis_x_utm32', 'nearest_geotis_y_utm32']].values
    distances = df['distance_meters'].values
    
    # Transform to WGS84
    transformer = Transformer.from_crs("EPSG:25832", "EPSG:4326", always_xy=True)
    query_lons, query_lats = transformer.transform(query_utm32[:, 0], query_utm32[:, 1])
    nearest_lons, nearest_lats = transformer.transform(nearest_utm32[:, 0], nearest_utm32[:, 1])
    
    # Create map
    center_lat = np.mean(query_lats)
    center_lon = np.mean(query_lons)
    
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=8,
        tiles='CartoDB Positron'
    )
    
    # Normalize distances for color mapping
    min_dist, max_dist = distances.min(), distances.max()
    
    # Add query points colored by distance
    for i, (lat, lon) in enumerate(zip(query_lats, query_lons)):
        distance = distances[i]
        
        # Color based on distance (green = close, red = far)
        norm_dist = (distance - min_dist) / (max_dist - min_dist)
        
        if norm_dist < 0.3:
            color = 'green'
            fill_color = 'lightgreen'
        elif norm_dist < 0.7:
            color = 'orange'
            fill_color = 'yellow'
        else:
            color = 'red'
            fill_color = 'pink'
        
        folium.CircleMarker(
            location=[lat, lon],
            radius=10,
            popup=f"1958 Site #{i+1}<br>Distance: {distance:.0f}m<br>Quality: {'Excellent' if distance < 500 else 'Good' if distance < 1000 else 'Fair'}",
            color=color,
            fillColor=fill_color,
            fillOpacity=0.8,
            weight=3
        ).add_to(m)
    
    # Add distance legend
    legend_html = '''
    <div style="position: fixed; 
                top: 10px; right: 10px; width: 180px; height: 120px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:12px; padding: 10px">
    <p><b>Distance Quality:</b><br>
    🟢 Excellent: < 500m<br>
    🟡 Good: 500-1000m<br>
    🔴 Fair: > 1000m<br><br>
    <b>Your range:</b><br>
    {:.0f}m - {:.0f}m</p>
    </div>
    '''.format(min_dist, max_dist)
    
    m.get_root().html.add_child(folium.Element(legend_html))
    
    m.save(save_html)
    print(f"✅ Distance-focused map saved as: {save_html}")
    
    return m

# Usage
if __name__ == "__main__":
    
    results_file = "1958_to_geotis_nearest_neighbors.csv"
    
    # Option 1: Clean, simple visualization
    plot_query_and_nearest_clean(results_file)
    
    # Option 2: Clustered view for better overview
    plot_with_clusters(results_file)
    
    # Option 3: Distance-focused view
    plot_distance_focused(results_file)