import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os
import seaborn as sns
from pathlib import Path

plt.style.use('ggplot')
sns.set_palette("colorblind")

script_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.dirname(os.path.dirname(script_dir))
data_dir = os.path.join(project_dir, "data")
output_dir = os.path.join(data_dir, "graphs")

Path(output_dir).mkdir(parents=True, exist_ok=True)

csv_files = [
    os.path.join(data_dir, "2_primeiros_algos(primeira rodada).csv"),
    os.path.join(data_dir, "2_primeiros_algos(segunda rodada).csv"),
    os.path.join(data_dir, "2_primeiros_algos(terceira rodada).csv"),
    os.path.join(data_dir, "2_primeiros_algos(quarta rodada).csv"),
    os.path.join(data_dir, "2_primeiros_algos(quinta rodada).csv")
]

def read_and_clean_csv(file_path):
    try:
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            return None
            
        print(f"Reading file: {file_path}")
        df = pd.read_csv(file_path)
        
        print(f"  Initial shape: {df.shape}")
        
        df['execution_time'] = df['execution_time'].astype(str).str.replace(',', '.').astype(float)
        
        print(f"  After cleaning shape: {df.shape}")
        print(f"  Languages: {df['language'].unique()}")
        print(f"  Algorithms: {df['algorithm'].unique()}")
        print(f"  Matrix sizes: {df['matrix_size'].unique()}")
        
        return df
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return None

dfs = []
for file in csv_files:
    df = read_and_clean_csv(file)
    if df is not None:
        dfs.append(df)

if not dfs:
    print("No valid CSV files found!")
    exit(1)

print(f"Read {len(dfs)} valid CSV files")

def calculate_average_execution_time():
    all_data = pd.concat(dfs)
    print(f"Combined data shape: {all_data.shape}")
    
    all_data['block_size'] = all_data['block_size'].fillna('default')
    
    avg_data = all_data.groupby(['language', 'algorithm', 'matrix_size'], as_index=False).agg({
        'execution_time': 'mean',
        'L1_DCM': 'mean',
        'L2_DCM': 'mean'
    })
    
    print(f"After groupby shape: {avg_data.shape}")
    
    print("\nSample of average data:")
    print(avg_data.head())
    
    output_path = os.path.join(data_dir, "average_execution_times.csv")
    avg_data.to_csv(output_path, index=False)
    print(f"Saved average data to {output_path}")
    
    return avg_data

def plot_average_execution_time(avg_data):
    plt.figure(figsize=(14, 8))
    
    print("\nPlotting execution times:")
    print(f"Languages: {avg_data['language'].unique()}")
    print(f"Algorithms: {avg_data['algorithm'].unique()}")
    
    plotted_data = False
    
    for algo in avg_data['algorithm'].unique():
        data = avg_data[avg_data['algorithm'] == algo]
        cpp_data = data[data['language'] == 'C++']
        java_data = data[data['language'] == 'Java']
        
        print(f"\nAlgorithm: {algo}")
        print(f"  C++ data points: {len(cpp_data)}")
        print(f"  Java data points: {len(java_data)}")
        
        if not cpp_data.empty:
            print(f"  C++ matrix sizes: {cpp_data['matrix_size'].tolist()}")
            print(f"  C++ execution times: {cpp_data['execution_time'].tolist()}")
            plt.plot(cpp_data['matrix_size'], cpp_data['execution_time'], 
                     marker='o', linestyle='-', label=f"{algo} (C++)")
            plotted_data = True
        
        if not java_data.empty:
            print(f"  Java matrix sizes: {java_data['matrix_size'].tolist()}")
            print(f"  Java execution times: {java_data['execution_time'].tolist()}")
            plt.plot(java_data['matrix_size'], java_data['execution_time'], 
                     marker='s', linestyle='--', label=f"{algo} (Java)")
            plotted_data = True
    
    plt.title('Average Execution Time by Algorithm and Matrix Size', fontsize=16)
    plt.xlabel('Matrix Size', fontsize=14)
    plt.ylabel('Execution Time (seconds)', fontsize=14)
    plt.grid(True)
    
    if plotted_data:
        plt.legend(loc='best')
        print("Legend created with plotted data")
    else:
        print("WARNING: No data plotted in execution time graph")
    
    plt.tight_layout()
    
    output_path = os.path.join(output_dir, 'average_execution_time.png')
    plt.savefig(output_path, dpi=300)
    print(f"Saved execution time plot to {output_path}")
    plt.close()

def create_average_table(avg_data):
    print("\nCreating average time tables:")
    
    cpp_data = avg_data[avg_data['language'] == 'C++']
    has_cpp_data = not cpp_data.empty
    print(f"C++ data available: {has_cpp_data}")
    
    # Handle Java data
    java_data = avg_data[avg_data['language'] == 'Java']
    has_java_data = not java_data.empty
    print(f"Java data available: {has_java_data}")
    
    if not has_cpp_data and not has_java_data:
        print("Warning: No data available for either C++ or Java heatmaps")
        return
    
    num_plots = sum([has_cpp_data, has_java_data])
    fig = plt.figure(figsize=(12, 8 * num_plots))
    plot_index = 1
    
    if has_cpp_data:
        pivot_cpp = cpp_data.pivot_table(
            values='execution_time',
            index='algorithm',
            columns='matrix_size',
            aggfunc='mean'
        )
        
        print(f"C++ pivot table shape: {pivot_cpp.shape}")
        print(f"C++ pivot table columns: {pivot_cpp.columns.tolist()}")
        print(f"C++ pivot table index: {pivot_cpp.index.tolist()}")
        
        if not pivot_cpp.empty:
            ax1 = fig.add_subplot(num_plots, 1, plot_index)
            sns.heatmap(pivot_cpp, annot=True, fmt=".3f", cmap="YlGnBu", ax=ax1)
            ax1.set_title('Average Execution Time (seconds) - C++', fontsize=16)
            ax1.set_xlabel('Matrix Size', fontsize=14)
            ax1.set_ylabel('Algorithm', fontsize=14)
            plot_index += 1
            print("Added C++ heatmap")
        else:
            print("Warning: C++ pivot table is empty")
    
    # Process Java data if available
    if has_java_data:
        # Create pivot table
        pivot_java = java_data.pivot_table(
            values='execution_time',
            index='algorithm',
            columns='matrix_size',
            aggfunc='mean'
        )
        
        print(f"Java pivot table shape: {pivot_java.shape}")
        print(f"Java pivot table columns: {pivot_java.columns.tolist()}")
        print(f"Java pivot table index: {pivot_java.index.tolist()}")
        
        if not pivot_java.empty:
            ax2 = fig.add_subplot(num_plots, 1, plot_index)
            sns.heatmap(pivot_java, annot=True, fmt=".3f", cmap="YlGnBu", ax=ax2)
            ax2.set_title('Average Execution Time (seconds) - Java', fontsize=16)
            ax2.set_xlabel('Matrix Size', fontsize=14)
            ax2.set_ylabel('Algorithm', fontsize=14)
            print("Added Java heatmap")
        else:
            print("Warning: Java pivot table is empty")
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'average_execution_time_table.png')
    plt.savefig(output_path, dpi=300)
    print(f"Saved average time table to {output_path}")
    plt.close()

# Plot speedup factor of Optimized vs Standard multiplication
def plot_speedup_factor(avg_data):
    print("\nCalculating speedup factors:")
    plt.figure(figsize=(12, 8))
    
    cpp_data = avg_data[avg_data['language'] == 'C++']
    
    if cpp_data.empty:
        print("Warning: No C++ data available for speedup factor plot")
        plt.close()
        return
    
    speedup_data = []
    
    matrix_sizes = sorted(cpp_data['matrix_size'].unique())
    print(f"Matrix sizes for speedup: {matrix_sizes}")
    
    # Calculate speedup for each matrix size
    for size in matrix_sizes:
        size_data = cpp_data[cpp_data['matrix_size'] == size]
        
        # Check if 'Multiplication' algorithm exists
        if 'Multiplication' not in size_data['algorithm'].values:
            print(f"Warning: Standard 'Multiplication' algorithm not found for matrix size {size}")
            print(f"Available algorithms: {size_data['algorithm'].values}")
            continue
        
        # Get standard multiplication time
        std_mult_time = size_data[size_data['algorithm'] == 'Multiplication']['execution_time'].values[0]
        print(f"Matrix size {size}: Standard multiplication time = {std_mult_time:.4f}s")
        
        # Calculate speedup for each optimized algorithm
        for algo in size_data['algorithm'].unique():
            if algo != 'Multiplication':
                algo_time = size_data[size_data['algorithm'] == algo]['execution_time'].values[0]
                speedup = std_mult_time / algo_time
                speedup_data.append({
                    'matrix_size': size,
                    'algorithm': algo,
                    'speedup': speedup
                })
                print(f"  {algo}: {algo_time:.4f}s, Speedup: {speedup:.2f}x")
    
    # Only proceed if we have speedup data
    if not speedup_data:
        print("Warning: No speedup data available")
        plt.close()
        return
    
    speedup_df = pd.DataFrame(speedup_data)
    
    for algo in speedup_df['algorithm'].unique():
        algo_data = speedup_df[speedup_df['algorithm'] == algo]
        plt.plot(algo_data['matrix_size'], algo_data['speedup'], marker='o', linestyle='-', label=algo)
    
    plt.axhline(y=1.0, color='r', linestyle='--', alpha=0.7, label='No Speedup')
    
    plt.title('Speedup Factor Compared to Standard Multiplication (C++)', fontsize=16)
    plt.xlabel('Matrix Size', fontsize=14)
    plt.ylabel('Speedup Factor (x times faster)', fontsize=14)
    plt.grid(True)
    plt.legend(loc='best')
    plt.tight_layout()
    
    output_path = os.path.join(output_dir, 'speedup_factor.png')
    plt.savefig(output_path, dpi=300)
    print(f"Saved speedup factor plot to {output_path}")
    plt.close()

# Plot cache miss rates for C++ algorithms
def plot_cache_miss_rates(avg_data):
    print("\nPlotting cache miss rates:")
    # Filter for C++ data only
    cpp_data = avg_data[avg_data['language'] == 'C++'].copy()
    
    if cpp_data.empty:
        print("Warning: No C++ data available for cache miss rate plot")
        return
    
    # Check if we have cache miss data
    if cpp_data['L1_DCM'].isnull().all() or cpp_data['L2_DCM'].isnull().all():
        print("Warning: No cache miss data (L1_DCM, L2_DCM) available")
        print(f"L1_DCM null count: {cpp_data['L1_DCM'].isnull().sum()}/{len(cpp_data)}")
        print(f"L2_DCM null count: {cpp_data['L2_DCM'].isnull().sum()}/{len(cpp_data)}")
        return
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8))
    
    for matrix_size in cpp_data['matrix_size'].unique():
        cpp_data.loc[cpp_data['matrix_size'] == matrix_size, 'operations'] = matrix_size**3
    
    cpp_data['L1_miss_rate'] = cpp_data['L1_DCM'] / cpp_data['operations']
    cpp_data['L2_miss_rate'] = cpp_data['L2_DCM'] / cpp_data['operations']
    
    print("\nL1 miss rates by algorithm:")
    for algo in cpp_data['algorithm'].unique():
        algo_data = cpp_data[cpp_data['algorithm'] == algo]
        if not algo_data['L1_miss_rate'].isnull().all():
            print(f"  {algo}: {algo_data['L1_miss_rate'].tolist()}")
            ax1.plot(algo_data['matrix_size'], algo_data['L1_miss_rate'], marker='o', linestyle='-', label=algo)
    
    ax1.set_title('L1 Cache Miss Rate per Operation', fontsize=16)
    ax1.set_xlabel('Matrix Size', fontsize=14)
    ax1.set_ylabel('L1 Cache Misses per Operation', fontsize=14)
    ax1.grid(True)
    ax1.legend(loc='best')
    
    # Plot L2 miss rates
    print("\nL2 miss rates by algorithm:")
    for algo in cpp_data['algorithm'].unique():
        algo_data = cpp_data[cpp_data['algorithm'] == algo]
        if not algo_data['L2_miss_rate'].isnull().all():
            print(f"  {algo}: {algo_data['L2_miss_rate'].tolist()}")
            ax2.plot(algo_data['matrix_size'], algo_data['L2_miss_rate'], marker='o', linestyle='-', label=algo)
    
    ax2.set_title('L2 Cache Miss Rate per Operation', fontsize=16)
    ax2.set_xlabel('Matrix Size', fontsize=14)
    ax2.set_ylabel('L2 Cache Misses per Operation', fontsize=14)
    ax2.grid(True)
    ax2.legend(loc='best')
    
    plt.tight_layout()
    output_path = os.path.join(output_dir, 'cache_miss_rates.png')
    plt.savefig(output_path, dpi=300)
    print(f"Saved cache miss rates plot to {output_path}")
    plt.close()

# Compare C++ vs Java performance
def plot_language_comparison(avg_data):
    print("\nComparing C++ vs Java performance:")
    # Get common algorithms and matrix sizes
    cpp_data = avg_data[avg_data['language'] == 'C++']
    java_data = avg_data[avg_data['language'] == 'Java']
    
    if cpp_data.empty or java_data.empty:
        print("Warning: Both C++ and Java data required for language comparison")
        return
    
    common_algos = set(cpp_data['algorithm'].unique()).intersection(set(java_data['algorithm'].unique()))
    common_sizes = set(cpp_data['matrix_size'].unique()).intersection(set(java_data['matrix_size'].unique()))
    
    print(f"Common algorithms: {common_algos}")
    print(f"Common matrix sizes: {common_sizes}")
    
    if not common_algos or not common_sizes:
        print("Warning: No common algorithms or matrix sizes between C++ and Java")
        return
    
    comparison_data = []
    
    for algo in common_algos:
        for size in common_sizes:
            cpp_time = cpp_data[(cpp_data['algorithm'] == algo) & (cpp_data['matrix_size'] == size)]['execution_time'].values
            java_time = java_data[(java_data['algorithm'] == algo) & (java_data['matrix_size'] == size)]['execution_time'].values
            
            if len(cpp_time) > 0 and len(java_time) > 0:
                ratio = java_time[0] / cpp_time[0]
                comparison_data.append({
                    'algorithm': algo,
                    'matrix_size': size,
                    'cpp_time': cpp_time[0],
                    'java_time': java_time[0],
                    'ratio': ratio  # Java:C++ ratio (>1 means Java is slower)
                })
                print(f"{algo}, size {size}: C++={cpp_time[0]:.4f}s, Java={java_time[0]:.4f}s, Ratio={ratio:.2f}")
    
    if not comparison_data:
        print("Warning: No valid comparison data points found")
        return
    
    comparison_df = pd.DataFrame(comparison_data)
    
    # Plot performance ratio
    plt.figure(figsize=(12, 8))
    
    for algo in comparison_df['algorithm'].unique():
        algo_data = comparison_df[comparison_df['algorithm'] == algo]
        plt.plot(algo_data['matrix_size'], algo_data['ratio'], marker='o', linestyle='-', label=algo)
    
    plt.axhline(y=1.0, color='r', linestyle='--', alpha=0.7, label='Equal Performance')
    
    plt.title('Java/C++ Performance Ratio', fontsize=16)
    plt.xlabel('Matrix Size', fontsize=14)
    plt.ylabel('Java Time / C++ Time', fontsize=14)
    plt.grid(True)
    plt.legend(loc='best')
    plt.tight_layout()
    
    output_path = os.path.join(output_dir, 'language_comparison.png')
    plt.savefig(output_path, dpi=300)
    print(f"Saved language comparison plot to {output_path}")
    plt.close()

if __name__ == "__main__":
    print(f"Starting analysis of matrix multiplication performance data...")
    avg_data = calculate_average_execution_time()
    
    print(f"\nGenerating visualizations in {output_dir}...")
    plot_average_execution_time(avg_data)
    create_average_table(avg_data)
    plot_speedup_factor(avg_data)
    plot_cache_miss_rates(avg_data)
    plot_language_comparison(avg_data)
    
    print("\nAll visualizations completed!")