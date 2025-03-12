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

primeira_rodada_file = os.path.join(data_dir, "2_primeiros_algos(primeira rodada).csv")

df = pd.read_csv(primeira_rodada_file)

df['execution_time'] = df['execution_time'].astype(str).str.replace(',', '.').astype(float)

# 1. Visualization 1: Execution Time by Algorithm and Matrix Size
def plot_execution_time_by_algorithm():
    plt.figure(figsize=(14, 8))
    
    for algo in df['algorithm'].unique():
        data = df[df['algorithm'] == algo]
        cpp_data = data[data['language'] == 'C++']
        java_data = data[data['language'] == 'Java']
        
        if not cpp_data.empty:
            plt.plot(cpp_data['matrix_size'], cpp_data['execution_time'], 
                     marker='o', linestyle='-', label=f"{algo} (C++)")
        
        if not java_data.empty:
            plt.plot(java_data['matrix_size'], java_data['execution_time'], 
                     marker='s', linestyle='--', label=f"{algo} (Java)")
    
    plt.title('Execution Time by Algorithm and Matrix Size', fontsize=16)
    plt.xlabel('Matrix Size', fontsize=14)
    plt.ylabel('Execution Time (seconds)', fontsize=14)
    plt.grid(True)
    plt.legend(loc='best')
    plt.tight_layout()
    
    plt.savefig(os.path.join(output_dir, 'execution_time_by_algorithm.png'), dpi=300)
    plt.close()

# 2. Visualization 2: C++ vs Java Execution Time Comparison
def plot_cpp_vs_java_comparison():
    plt.figure(figsize=(12, 8))
    
    cpp_algos = set(df[df['language'] == 'C++']['algorithm'].unique())
    java_algos = set(df[df['language'] == 'Java']['algorithm'].unique())
    common_algos = cpp_algos.intersection(java_algos)
    
    for algo in common_algos:
        cpp_data = df[(df['language'] == 'C++') & (df['algorithm'] == algo)]
        java_data = df[(df['language'] == 'Java') & (df['algorithm'] == algo)]
        
        common_sizes = set(cpp_data['matrix_size']).intersection(set(java_data['matrix_size']))
        
        for size in sorted(common_sizes):
            cpp_time = cpp_data[cpp_data['matrix_size'] == size]['execution_time'].values[0]
            java_time = java_data[java_data['matrix_size'] == size]['execution_time'].values[0]
            
            x = [cpp_time, java_time]
            y = [f"{algo} (Size {size})", f"{algo} (Size {size})"]
            
            plt.plot(x, y, 'o-', label=f"{algo} (Size {size})" if size == min(common_sizes) else "")
    
    plt.axvline(x=0, color='k', linestyle='-', alpha=0.3)
    plt.grid(True, axis='x')
    plt.title('C++ vs Java Execution Time Comparison', fontsize=16)
    plt.xlabel('Execution Time (seconds)', fontsize=14)
    plt.tight_layout()
    
    handles, labels = plt.gca().get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    plt.legend(by_label.values(), by_label.keys(), loc='best')
    
    plt.savefig(os.path.join(output_dir, 'cpp_vs_java_comparison.png'), dpi=300)
    plt.close()

# 3. Visualization 3: Cache Misses vs Matrix Size for C++ Algorithms
def plot_cache_misses():
    cpp_df = df[df['language'] == 'C++']
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(18, 8))
    
    for algo in cpp_df['algorithm'].unique():
        data = cpp_df[cpp_df['algorithm'] == algo]
        ax1.plot(data['matrix_size'], data['L1_DCM'], marker='o', linestyle='-', label=algo)
    
    ax1.set_title('L1 Data Cache Misses vs Matrix Size', fontsize=16)
    ax1.set_xlabel('Matrix Size', fontsize=14)
    ax1.set_ylabel('L1 Data Cache Misses', fontsize=14)
    ax1.grid(True)
    ax1.legend(loc='best')
    
    for algo in cpp_df['algorithm'].unique():
        data = cpp_df[cpp_df['algorithm'] == algo]
        ax2.plot(data['matrix_size'], data['L2_DCM'], marker='o', linestyle='-', label=algo)
    
    ax2.set_title('L2 Data Cache Misses vs Matrix Size', fontsize=16)
    ax2.set_xlabel('Matrix Size', fontsize=14)
    ax2.set_ylabel('L2 Data Cache Misses', fontsize=14)
    ax2.grid(True)
    ax2.legend(loc='best')
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'cache_misses.png'), dpi=300)
    plt.close()

# 4. Visualization 4: Performance Comparison for Each Matrix Size
def plot_performance_by_matrix_size():
    for size in sorted(df['matrix_size'].unique()):
        size_data = df[df['matrix_size'] == size]
        
        plt.figure(figsize=(14, 8))
        
        algo_lang = []
        for _, row in size_data.iterrows():
            algo_lang.append(f"{row['algorithm']} ({row['language']})")
        
        times = size_data['execution_time'].values
        
        bars = plt.bar(algo_lang, times)
        
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{height:.3f}s',
                    ha='center', va='bottom', rotation=0)
        
        plt.title(f'Execution Time Comparison for Matrix Size {size}x{size}', fontsize=16)
        plt.xlabel('Algorithm', fontsize=14)
        plt.ylabel('Execution Time (seconds)', fontsize=14)
        plt.xticks(rotation=45, ha='right')
        plt.grid(True, axis='y')
        plt.tight_layout()
        
        plt.savefig(os.path.join(output_dir, f'performance_matrix_size_{size}.png'), dpi=300)
        plt.close()

# 5. Visualization 5: Cache Efficiency (Execution Time / Cache Misses)
def plot_cache_efficiency():
    cpp_df = df[df['language'] == 'C++'].copy()
    
    cpp_df['Time_per_L1_miss'] = cpp_df['execution_time'] / cpp_df['L1_DCM'] * 1e9  # in nanoseconds
    cpp_df['Time_per_L2_miss'] = cpp_df['execution_time'] / cpp_df['L2_DCM'] * 1e9  # in nanoseconds
    
    plt.figure(figsize=(12, 8))
    
    for algo in cpp_df['algorithm'].unique():
        algo_data = cpp_df[cpp_df['algorithm'] == algo]
        plt.plot(algo_data['matrix_size'], algo_data['Time_per_L1_miss'], 
                 marker='o', linestyle='-', label=f"{algo} (L1)")
        plt.plot(algo_data['matrix_size'], algo_data['Time_per_L2_miss'], 
                 marker='s', linestyle='--', label=f"{algo} (L2)")
    
    plt.title('Cache Efficiency (Time per Cache Miss)', fontsize=16)
    plt.xlabel('Matrix Size', fontsize=14)
    plt.ylabel('Nanoseconds per Cache Miss', fontsize=14)
    plt.grid(True)
    plt.legend(loc='best')
    plt.tight_layout()
    
    plt.savefig(os.path.join(output_dir, 'cache_efficiency.png'), dpi=300)
    plt.close()

if __name__ == "__main__":
    print(f"Saving visualizations to {output_dir}...")
    plot_execution_time_by_algorithm()
    plot_cpp_vs_java_comparison()
    plot_cache_misses()
    plot_performance_by_matrix_size()
    plot_cache_efficiency()
    print("All visualizations completed!")