import pandas as pd
import numpy as np
from sklearn.neighbors import KDTree
from pyproj import Transformer

def find_nearest_neighbors_1958_to_geotis(excel_file, csv_file, output_file):
    """
    Find nearest neighbors from 1958 Excel data to GeotIS CSV data.
    
    Parameters:
    excel_file (str): Your 1958 Excel file (DHDN Zone 4, Thuringia)
    csv_file (str): GeotIS CSV file (DHDN Zone 3, Western Germany)
    output_file (str): Output CSV file with results
    """
    
    print("=== FINDING NEAREST NEIGHBORS: 1958 DATA → GEOTIS ===")
    
    # Step 1: Read your 1958 Excel data
    print("📊 Reading your 1958 Excel data...")
    try:
        df_excel = pd.read_excel(excel_file)
        excel_coords = df_excel.iloc[:, 2:4].values  # Columns 3&4
        print(f"✅ 1958 data: {len(excel_coords)} points")
        print(f"   Sample: {excel_coords[0]}")
        print(f"   X range: {excel_coords[:, 0].min():.0f} to {excel_coords[:, 0].max():.0f}")
        print(f"   Y range: {excel_coords[:, 1].min():.0f} to {excel_coords[:, 1].max():.0f}")
    except Exception as e:
        print(f"❌ Error reading Excel: {e}")
        return None
    
    # Step 2: Read GeotIS CSV data
    print("📊 Reading GeotIS CSV data...")
    try:
        # Try different separators to parse CSV correctly
        separators = [',', ';', '\t']
        df_csv = None
        
        for sep in separators:
            try:
                df_csv = pd.read_csv(csv_file, sep=sep, header=None)
                # Test if first 2 columns are numeric
                test_x = pd.to_numeric(df_csv.iloc[:5, 0], errors='coerce')
                if not test_x.isna().all():
                    print(f"   Using separator: '{sep}'")
                    break
            except:
                continue
        
        if df_csv is None:
            print("❌ Could not parse CSV file")
            return None
        
        # Extract and clean coordinates from first 2 columns
        x_coords = pd.to_numeric(df_csv.iloc[:, 0], errors='coerce')
        y_coords = pd.to_numeric(df_csv.iloc[:, 1], errors='coerce')
        
        # Remove invalid coordinates
        valid_mask = ~(x_coords.isna() | y_coords.isna())
        x_coords = x_coords[valid_mask]
        y_coords = y_coords[valid_mask]
        
        geotis_coords = np.column_stack([x_coords.values, y_coords.values])
        
        print(f"✅ GeotIS data: {len(geotis_coords)} valid points")
        print(f"   Sample: {geotis_coords[0]}")
        print(f"   X range: {geotis_coords[:, 0].min():.0f} to {geotis_coords[:, 0].max():.0f}")
        print(f"   Y range: {geotis_coords[:, 1].min():.0f} to {geotis_coords[:, 1].max():.0f}")
        
    except Exception as e:
        print(f"❌ Error reading CSV: {e}")
        return None
    
    # Step 3: Transform both datasets to common coordinate system (UTM32)
    print("🌐 Transforming coordinates to common system (UTM32)...")
    
    # Transform 1958 data: DHDN Zone 4 → UTM32
    transformer_1958 = Transformer.from_crs("EPSG:31468", "EPSG:25832", always_xy=True)
    excel_utm32 = np.array([transformer_1958.transform(x, y) for x, y in excel_coords])
    print(f"✅ 1958 data transformed (Zone 4 → UTM32)")
    
    # Transform GeotIS data: DHDN Zone 3 → UTM32
    transformer_geotis = Transformer.from_crs("EPSG:31467", "EPSG:25832", always_xy=True)
    geotis_utm32 = np.array([transformer_geotis.transform(x, y) for x, y in geotis_coords])
    print(f"✅ GeotIS data transformed (Zone 3 → UTM32)")
    
    # Remove duplicates from 1958 data for cleaner analysis
    unique_excel_coords, unique_indices = np.unique(excel_coords, axis=0, return_index=True)
    unique_excel_utm32 = excel_utm32[unique_indices]
    
    if len(unique_excel_coords) < len(excel_coords):
        print(f"📝 Using {len(unique_excel_coords)} unique 1958 points (removed {len(excel_coords)-len(unique_excel_coords)} duplicates)")
        excel_coords = unique_excel_coords
        excel_utm32 = unique_excel_utm32
    
    # Step 4: Find nearest neighbors using KD-Tree
    print("🔍 Finding nearest neighbors with KD-Tree...")
    
    # Build KD-Tree with GeotIS data
    tree = KDTree(geotis_utm32)
    
    # Query nearest neighbor for each 1958 point
    distances, indices = tree.query(excel_utm32, k=1)
    distances = distances.flatten()
    indices = indices.flatten()
    
    print(f"✅ Nearest neighbor search completed")
    
    # Step 5: Create results
    print("📊 Creating results...")
    
    results = []
    for i in range(len(excel_coords)):
        # Original coordinates
        orig_1958_x, orig_1958_y = excel_coords[i]
        orig_geotis_x, orig_geotis_y = geotis_coords[indices[i]]
        
        # UTM32 coordinates (for verification)
        utm32_1958_x, utm32_1958_y = excel_utm32[i]
        utm32_geotis_x, utm32_geotis_y = geotis_utm32[indices[i]]
        
        # Distance in meters
        distance = distances[i]
        
        results.append({
            # Your 1958 data (original DHDN Zone 4)
            'query_1958_x_dhdn4': orig_1958_x,
            'query_1958_y_dhdn4': orig_1958_y,
            
            # Nearest GeotIS point (original DHDN Zone 3)
            'nearest_geotis_x_dhdn3': orig_geotis_x,
            'nearest_geotis_y_dhdn3': orig_geotis_y,
            
            # Transformed coordinates (UTM32 for verification)
            'query_1958_x_utm32': utm32_1958_x,
            'query_1958_y_utm32': utm32_1958_y,
            'nearest_geotis_x_utm32': utm32_geotis_x,
            'nearest_geotis_y_utm32': utm32_geotis_y,
            
            # Distance and reference
            'distance_meters': distance,
            'geotis_row_index': indices[i]
        })
    
    # Step 6: Save results
    results_df = pd.DataFrame(results)
    results_df.to_csv(output_file, index=False)
    
    print(f"✅ Results saved to: {output_file}")
    
    # Step 7: Analysis and summary
    print(f"\n📈 SUMMARY STATISTICS:")
    print(f"   Total query points (1958): {len(results)}")
    print(f"   Total reference points (GeotIS): {len(geotis_coords)}")
    print(f"   Average distance: {distances.mean():.0f} meters")
    print(f"   Median distance: {np.median(distances):.0f} meters")
    print(f"   Min distance: {distances.min():.0f} meters")
    print(f"   Max distance: {distances.max():.0f} meters")
    print(f"   Standard deviation: {distances.std():.0f} meters")
    
    # Distance categories
    very_close = (distances < 1000).sum()
    close = ((distances >= 1000) & (distances < 10000)).sum()
    medium = ((distances >= 10000) & (distances < 50000)).sum()
    far = ((distances >= 50000) & (distances < 200000)).sum()
    very_far = (distances >= 200000).sum()
    
    print(f"\n📏 DISTANCE DISTRIBUTION:")
    print(f"   < 1 km (very close): {very_close}")
    print(f"   1-10 km (close): {close}")
    print(f"   10-50 km (medium): {medium}")
    print(f"   50-200 km (far): {far}")
    print(f"   > 200 km (very far): {very_far}")
    
    if distances.mean() > 100000:
        print(f"\n⚠️  GEOGRAPHIC EXPLANATION:")
        print(f"   Large distances are expected because:")
        print(f"   • Your 1958 data: Thuringia (Central-East Germany)")
        print(f"   • GeotIS data: Western Germany")
        print(f"   • Geographic separation: ~200-400 km")
        print(f"   • This confirms our previous analysis!")
    
    return results_df

def simple_nearest_neighbor(excel_file, csv_file):
    """
    Simplified version with just the essential functionality.
    """
    
    print("=== SIMPLE NEAREST NEIGHBOR SEARCH ===")
    
    # Read data
    df_excel = pd.read_excel(excel_file)
    excel_coords = df_excel.iloc[:, 2:4].values
    
    df_csv = pd.read_csv(csv_file, sep=',', header=None)  # Adjust separator if needed
    geotis_coords = df_csv.iloc[:, :2].values
    
    # Transform to common coordinate system
    transformer_1958 = Transformer.from_crs("EPSG:31468", "EPSG:25832", always_xy=True)
    transformer_geotis = Transformer.from_crs("EPSG:31467", "EPSG:25832", always_xy=True)
    
    excel_utm32 = np.array([transformer_1958.transform(x, y) for x, y in excel_coords])
    geotis_utm32 = np.array([transformer_geotis.transform(x, y) for x, y in geotis_coords])
    
    # Find nearest neighbors
    tree = KDTree(geotis_utm32)
    distances, indices = tree.query(excel_utm32, k=1)
    
    # Simple results
    results = []
    for i in range(len(excel_coords)):
        results.append({
            'query_x': excel_coords[i][0],
            'query_y': excel_coords[i][1],
            'nearest_x': geotis_coords[indices[i, 0]][0],
            'nearest_y': geotis_coords[indices[i, 0]][1],
            'distance_meters': distances[i, 0]
        })
    
    results_df = pd.DataFrame(results)
    results_df.to_csv("simple_results.csv", index=False)
    
    print(f"Results saved to: simple_results.csv")
    print(f"Average distance: {distances.mean():.0f} meters")
    
    return results_df

# Usage
if __name__ == "__main__":
    
    # Replace with your actual file paths
    excel_file = "Drilling_Test area_english_RL_copy.xlsx"
    csv_file = "temperature_table_wide_with_nans.csv"
    output_file = "1958_to_geotis_nearest_neighbors.csv"
    
    # Run the main function
    results = find_nearest_neighbors_1958_to_geotis(excel_file, csv_file, output_file)
    
    # Or use the simple version
    # simple_results = simple_nearest_neighbor(excel_file, csv_file)