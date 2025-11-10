# KD-Tree Geospatial Nearest Neighbor Matching

Find nearest neighbors between geospatial datasets using KD-Tree spatial indexing. Matches historical drilling data with modern reference data across different coordinate systems.

## Installation

```bash
pip install pandas numpy scikit-learn pyproj folium openpyxl
```

## Quick Start

```python
from kDtree import find_nearest_neighbors_1958_to_geotis

# Match your data
results = find_nearest_neighbors_1958_to_geotis(
    excel_file="your_data.xlsx",
    csv_file="reference_data.csv",
    output_file="results.csv"
)
```

## Visualize Results

```python
from KDTree_vis import plot_query_and_nearest_clean

plot_query_and_nearest_clean("results.csv", save_html="map.html")
```
![alt text](KD-Tree-Geospatial-Nearest-Neighbor-Matching\Nearest-neighbour.png)

## Features

- Fast matching using KD-Tree (O(log n) complexity)
- Multi-projection support (DHDN Zone 3, Zone 4, UTM32)
- Automatic CSV parsing (detects separators)
- 3 visualization types for different needs
- Distance statistics and quality analysis

## Input Data

- **Excel**: Columns 3-4 contain X, Y coordinates (DHDN Zone 4)
- **CSV**: Columns 1-2 contain X, Y coordinates (DHDN Zone 3)

## Output

CSV file with matched coordinate pairs, transformed coordinates, and distances between points.

## Functions

### `find_nearest_neighbors_1958_to_geotis(excel_file, csv_file, output_file)`
Main matching function. Returns pandas DataFrame with results.

### `plot_query_and_nearest_clean(results_csv, save_html)`
Clean map with red (1958) and blue (GeotIS) points, connected by lines.

### `plot_with_clusters(results_csv, save_html)`
Clustered view with point grouping for large datasets.

### `plot_distance_focused(results_csv, save_html)`
Map colored by distance quality: green (close) to red (far).

## Example

```python
# Process data
results = find_nearest_neighbors_1958_to_geotis(
    "Drilling_Test_area_english_RL_copy.xlsx",
    "temperature_table_wide_with_nans.csv",
    "matched_pairs.csv"
)

# Get statistics
print(f"Average distance: {results['distance_meters'].mean():.0f}m")

# Create maps
plot_query_and_nearest_clean("matched_pairs.csv")
plot_distance_focused("matched_pairs.csv")
```

## License

MIT
# KD-Tree-Geospatial-Nearest-Neighbor-Matching
Find nearest neighbors between geospatial datasets using KD-Tree spatial indexing. Matches historical drilling data with modern reference data across different coordinate systems
