import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

GRAPHS_DIR = 'graphs'
if not os.path.exists(GRAPHS_DIR):
    os.makedirs(GRAPHS_DIR)

EXEC_TIME_DIR = os.path.join(GRAPHS_DIR, 'execution_time')
CACHE_DIR = os.path.join(GRAPHS_DIR, 'cache')
COMPARISON_DIR = os.path.join(GRAPHS_DIR, 'comparison')

for directory in [EXEC_TIME_DIR, CACHE_DIR, COMPARISON_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)

avg_data = pd.read_csv('average_time_and_cache_misses_aggregated_per_language_algorithm_matrix_size_and_block_size.csv')

plt.style.use('ggplot')
sns.set(style="whitegrid")
plt.rcParams.update({'font.size': 12})
plt.rcParams['figure.figsize'] = [12, 8]

def format_time(x, pos):
    return f'{x:.2f}s'

def format_cache_misses(x, pos):
    if x < 1e6:
        return f'{x/1e3:.1f}K'
    elif x < 1e9:
        return f'{x/1e6:.1f}M'
    else:
        return f'{x/1e9:.1f}B'

standard_sizes = [600, 1000, 1400, 1800, 2200, 2600, 3000]
large_sizes = [4096, 6144, 8192, 10240]

# 1. C++ vs Java execution time based on matrix size
def plot_cpp_vs_java_time():
    standard_algos = ['Multiplication', 'Line Multiplication', 'Block Multiplication']
    cpp_data = avg_data[(avg_data['language'] == 'C++') & 
                        (avg_data['algorithm'].isin(standard_algos)) & 
                        (avg_data['matrix_size'].isin(standard_sizes))]
    
    java_data = avg_data[(avg_data['language'] == 'Java') & 
                         (avg_data['algorithm'].isin(standard_algos)) & 
                         (avg_data['matrix_size'].isin(standard_sizes))]
    
    for algo in standard_algos:
        plt.figure()
        
        if algo == 'Block Multiplication':
            for block_size in [128.0, 256.0, 512.0]:
                cpp_time = cpp_data[(cpp_data['algorithm'] == algo) & 
                                    (cpp_data['block_size'] == block_size)]
                java_time = java_data[(java_data['algorithm'] == algo) & 
                                      (java_data['block_size'] == block_size)]
                
                plt.plot(cpp_time['matrix_size'], cpp_time['execution_time'], 
                         marker='o', label=f'C++ (Block Size: {int(block_size)})')
                plt.plot(java_time['matrix_size'], java_time['execution_time'], 
                         marker='s', label=f'Java (Block Size: {int(block_size)})')
        else:
            cpp_time = cpp_data[cpp_data['algorithm'] == algo]
            java_time = java_data[java_data['algorithm'] == algo]
            
            plt.plot(cpp_time['matrix_size'], cpp_time['execution_time'], 
                     marker='o', label='C++')
            plt.plot(java_time['matrix_size'], java_time['execution_time'], 
                     marker='s', label='Java')
        
        plt.title(f'C++ vs Java Execution Time: {algo}')
        plt.xlabel('Matrix Size')
        plt.ylabel('Execution Time (seconds)')
        plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(os.path.join(COMPARISON_DIR, f'cpp_vs_java_{algo.replace(" ", "_")}.png'))
        plt.close()

# 2. Average execution time per algorithm in C++ and Java
def plot_algo_comparison():
    for language in ['C++', 'Java']:
        data = avg_data[(avg_data['language'] == language) & 
                        (avg_data['matrix_size'].isin(standard_sizes))]
        
        algorithms = data['algorithm'].unique()
        algorithms = [a for a in algorithms if 'large sizes' not in a]
        
        plt.figure()
        for algo in algorithms:
            if algo == 'Block Multiplication':
                algo_data = data[data['algorithm'] == algo].groupby('matrix_size')['execution_time'].mean().reset_index()
                plt.plot(algo_data['matrix_size'], algo_data['execution_time'], marker='o', label=algo)
            elif 'MultiCore' not in algo:  # Exclude MultiCore for cleaner comparison
                algo_data = data[data['algorithm'] == algo]
                plt.plot(algo_data['matrix_size'], algo_data['execution_time'], marker='o', label=algo)
        
        plt.title(f'Algorithm Comparison - {language}')
        plt.xlabel('Matrix Size')
        plt.ylabel('Execution Time (seconds)')
        plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(os.path.join(EXEC_TIME_DIR, f'algo_comparison_{language.replace("+", "p")}.png'))
        plt.close()

# 3. Cache efficiency per algorithm in C++
def plot_cache_efficiency():
    cpp_data = avg_data[avg_data['language'] == 'C++']
    
    for algo in cpp_data['algorithm'].unique():
        if 'large sizes' not in algo:  # Exclude large sizes for cleaner plots
            algo_data = cpp_data[cpp_data['algorithm'] == algo]
            
            if algo == 'Block Multiplication':
                for block_size in [128.0, 256.0, 512.0]:
                    block_data = algo_data[algo_data['block_size'] == block_size]
                    
                    # Plot L1 cache misses
                    plt.figure()
                    plt.plot(block_data['matrix_size'], block_data['L1_DCM'], marker='o')
                    plt.title(f'L1 Cache Misses: {algo} (Block Size: {int(block_size)})')
                    plt.xlabel('Matrix Size')
                    plt.ylabel('L1 Cache Misses')
                    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
                    plt.grid(True)
                    plt.tight_layout()
                    plt.savefig(os.path.join(CACHE_DIR, f'L1_cache_misses_{algo.replace(" ", "_")}_block_{int(block_size)}.png'))
                    plt.close()
                    
                    # Plot L2 cache misses
                    plt.figure()
                    plt.plot(block_data['matrix_size'], block_data['L2_DCM'], marker='o')
                    plt.title(f'L2 Cache Misses: {algo} (Block Size: {int(block_size)})')
                    plt.xlabel('Matrix Size')
                    plt.ylabel('L2 Cache Misses')
                    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
                    plt.grid(True)
                    plt.tight_layout()
                    plt.savefig(os.path.join(CACHE_DIR, f'L2_cache_misses_{algo.replace(" ", "_")}_block_{int(block_size)}.png'))
                    plt.close()
            else:
                # Plot L1 cache misses
                plt.figure()
                plt.plot(algo_data['matrix_size'], algo_data['L1_DCM'], marker='o')
                plt.title(f'L1 Cache Misses: {algo}')
                plt.xlabel('Matrix Size')
                plt.ylabel('L1 Cache Misses')
                plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
                plt.grid(True)
                plt.tight_layout()
                plt.savefig(os.path.join(CACHE_DIR, f'L1_cache_misses_{algo.replace(" ", "_")}.png'))
                plt.close()
                
                # Plot L2 cache misses
                plt.figure()
                plt.plot(algo_data['matrix_size'], algo_data['L2_DCM'], marker='o')
                plt.title(f'L2 Cache Misses: {algo}')
                plt.xlabel('Matrix Size')
                plt.ylabel('L2 Cache Misses')
                plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
                plt.grid(True)
                plt.tight_layout()
                plt.savefig(os.path.join(CACHE_DIR, f'L2_cache_misses_{algo.replace(" ", "_")}.png'))
                plt.close()
    
    plt.figure(figsize=(14, 10))
    for algo in ['Multiplication', 'Line Multiplication', 'Block Multiplication']:
        if algo == 'Block Multiplication':
            algo_data = cpp_data[(cpp_data['algorithm'] == algo) & 
                                 (cpp_data['block_size'] == 256.0) &
                                 (cpp_data['matrix_size'].isin(standard_sizes))]
        else:
            algo_data = cpp_data[(cpp_data['algorithm'] == algo) & 
                               (cpp_data['matrix_size'].isin(standard_sizes))]
        
        plt.plot(algo_data['matrix_size'], algo_data['L1_DCM'], marker='o', 
                 label=f'{algo} - L1')
    
    plt.title('L1 Cache Misses Comparison')
    plt.xlabel('Matrix Size')
    plt.ylabel('Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'L1_cache_misses_comparison.png'))
    plt.close()
    
    # L2 Cache comparison
    plt.figure(figsize=(14, 10))
    for algo in ['Multiplication', 'Line Multiplication', 'Block Multiplication']:
        if algo == 'Block Multiplication':
            algo_data = cpp_data[(cpp_data['algorithm'] == algo) & 
                                 (cpp_data['block_size'] == 256.0) &
                                 (cpp_data['matrix_size'].isin(standard_sizes))]
        else:
            algo_data = cpp_data[(cpp_data['algorithm'] == algo) & 
                               (cpp_data['matrix_size'].isin(standard_sizes))]
        
        plt.plot(algo_data['matrix_size'], algo_data['L2_DCM'], marker='o', 
                 label=f'{algo} - L2')
    
    plt.title('L2 Cache Misses Comparison')
    plt.xlabel('Matrix Size')
    plt.ylabel('Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'L2_cache_misses_comparison.png'))
    plt.close()

# 4. Block size impact analysis for Block Multiplication
def plot_block_size_impact():
    block_data = avg_data[avg_data['algorithm'] == 'Block Multiplication']
    
    for language in ['C++', 'Java']:
        lang_data = block_data[block_data['language'] == language]
        
        plt.figure()
        for block_size in [128.0, 256.0, 512.0]:
            block_size_data = lang_data[lang_data['block_size'] == block_size]
            plt.plot(block_size_data['matrix_size'], block_size_data['execution_time'], 
                     marker='o', label=f'Block Size: {int(block_size)}')
        
        plt.title(f'Impact of Block Size on Execution Time - {language}')
        plt.xlabel('Matrix Size')
        plt.ylabel('Execution Time (seconds)')
        plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(os.path.join(EXEC_TIME_DIR, f'block_size_impact_{language.replace("+", "p")}.png'))
        plt.close()
        
        if language == 'C++':
            # L1 cache misses
            plt.figure()
            for block_size in [128.0, 256.0, 512.0]:
                block_size_data = lang_data[lang_data['block_size'] == block_size]
                plt.plot(block_size_data['matrix_size'], block_size_data['L1_DCM'], 
                         marker='o', label=f'Block Size: {int(block_size)}')
            
            plt.title('Impact of Block Size on L1 Cache Misses')
            plt.xlabel('Matrix Size')
            plt.ylabel('L1 Cache Misses')
            plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
            plt.legend()
            plt.grid(True)
            plt.tight_layout()
            plt.savefig(os.path.join(CACHE_DIR, 'block_size_impact_L1_cache.png'))
            plt.close()
            
            # L2 cache misses
            plt.figure()
            for block_size in [128.0, 256.0, 512.0]:
                block_size_data = lang_data[lang_data['block_size'] == block_size]
                plt.plot(block_size_data['matrix_size'], block_size_data['L2_DCM'], 
                         marker='o', label=f'Block Size: {int(block_size)}')
            
            plt.title('Impact of Block Size on L2 Cache Misses')
            plt.xlabel('Matrix Size')
            plt.ylabel('L2 Cache Misses')
            plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
            plt.legend()
            plt.grid(True)
            plt.tight_layout()
            plt.savefig(os.path.join(CACHE_DIR, 'block_size_impact_L2_cache.png'))
            plt.close()

# 5. Execution time vs Cache misses correlation
def plot_time_vs_cache():
    cpp_data = avg_data[avg_data['language'] == 'C++']
    
    plt.figure()
    for algo in cpp_data['algorithm'].unique():
        if 'large sizes' not in algo and 'MultiCore' not in algo:  
            if algo == 'Block Multiplication':
                algo_data = cpp_data[(cpp_data['algorithm'] == algo) & 
                                    (cpp_data['block_size'] == 256.0)]
            else:
                algo_data = cpp_data[cpp_data['algorithm'] == algo]
            
            plt.scatter(algo_data['L1_DCM'], algo_data['execution_time'], 
                       label=algo, alpha=0.7)
    
    plt.title('Execution Time vs L1 Cache Misses')
    plt.xlabel('L1 Cache Misses')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().xaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'time_vs_L1_cache.png'))
    plt.close()
    
    plt.figure()
    for algo in cpp_data['algorithm'].unique():
        if 'large sizes' not in algo and 'MultiCore' not in algo:  # Filter for clarity
            if algo == 'Block Multiplication':
                algo_data = cpp_data[(cpp_data['algorithm'] == algo) & 
                                    (cpp_data['block_size'] == 256.0)]
            else:
                algo_data = cpp_data[cpp_data['algorithm'] == algo]
            
            plt.scatter(algo_data['L2_DCM'], algo_data['execution_time'], 
                       label=algo, alpha=0.7)
    
    plt.title('Execution Time vs L2 Cache Misses')
    plt.xlabel('L2 Cache Misses')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().xaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'time_vs_L2_cache.png'))
    plt.close()

# 6. Large matrix sizes performance
def plot_large_matrix_performance():
    large_data = avg_data[avg_data['algorithm'].str.contains('large sizes')]
    
    plt.figure(figsize=(14, 10))
    for language in ['C++', 'Java']:
        lang_data = large_data[large_data['language'] == language]
        
        for block_size in [128.0, 256.0, 512.0]:
            block_data = lang_data[lang_data['block_size'] == block_size]
            plt.plot(block_data['matrix_size'], block_data['execution_time'], 
                     marker='o', label=f'{language} (Block Size: {int(block_size)})')
    
    plt.title('Execution Time for Large Matrix Sizes')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'large_matrix_performance.png'))
    plt.close()
    
    cpp_large = large_data[large_data['language'] == 'C++']
    
    # L1 cache misses
    plt.figure(figsize=(14, 10))
    for block_size in [128.0, 256.0, 512.0]:
        block_data = cpp_large[cpp_large['block_size'] == block_size]
        plt.plot(block_data['matrix_size'], block_data['L1_DCM'], 
                 marker='o', label=f'Block Size: {int(block_size)}')
    
    plt.title('L1 Cache Misses for Large Matrix Sizes')
    plt.xlabel('Matrix Size')
    plt.ylabel('L1 Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'large_matrix_L1_cache.png'))
    plt.close()
    
    # L2 cache misses
    plt.figure(figsize=(14, 10))
    for block_size in [128.0, 256.0, 512.0]:
        block_data = cpp_large[cpp_large['block_size'] == block_size]
        plt.plot(block_data['matrix_size'], block_data['L2_DCM'], 
                 marker='o', label=f'Block Size: {int(block_size)}')
    
    plt.title('L2 Cache Misses for Large Matrix Sizes')
    plt.xlabel('Matrix Size')
    plt.ylabel('L2 Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'large_matrix_L2_cache.png'))
    plt.close()

# 7. Execution time growth with matrix size (log scale)
def plot_growth_analysis():
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        for algo in ['Multiplication', 'Line Multiplication', 'Block Multiplication']:
            data = avg_data[(avg_data['language'] == language) & 
                          (avg_data['algorithm'] == algo)]
            
            if algo == 'Block Multiplication':
                data = data[data['block_size'] == 256.0]
            
            data = data[data['matrix_size'].isin(standard_sizes)]
            
            plt.plot(data['matrix_size'], data['execution_time'], 
                    marker='o', label=f'{language} - {algo}')
    
    plt.title('Execution Time Growth with Matrix Size')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds) - Log Scale')
    plt.yscale('log')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'execution_time_growth_log_scale.png'))
    plt.close()


# Function to plot Line Multiplication performance across all matrix sizes
def plot_line_multiplication_full_range():
    # Define all matrix sizes from standard and large
    all_sizes = standard_sizes + large_sizes
    
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        # Get standard Line Multiplication data
        standard_data = avg_data[(avg_data['language'] == language) & 
                               (avg_data['algorithm'] == 'Line Multiplication') &
                               (avg_data['matrix_size'].isin(standard_sizes))]
        
        # Get large sizes Line Multiplication data
        large_data = avg_data[(avg_data['language'] == language) & 
                             (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                             (avg_data['matrix_size'].isin(large_sizes))]
        
        # Combine the data
        combined_data = pd.concat([standard_data, large_data])
        combined_data = combined_data.sort_values('matrix_size')
        
        # Plot the combined data
        plt.plot(combined_data['matrix_size'], combined_data['execution_time'], 
                marker='o', label=f'{language} Line Multiplication')
    
    plt.xticks(all_sizes, [str(size) for size in all_sizes], rotation=45)
    
    plt.title('Line Multiplication: Full Matrix Size Range (600-10240)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'line_multiplication_full_range.png'))
    plt.close()
    
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        # Reuse the combined data from above
        standard_data = avg_data[(avg_data['language'] == language) & 
                               (avg_data['algorithm'] == 'Line Multiplication') &
                               (avg_data['matrix_size'].isin(standard_sizes))]
        
        large_data = avg_data[(avg_data['language'] == language) & 
                             (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                             (avg_data['matrix_size'].isin(large_sizes))]
        
        combined_data = pd.concat([standard_data, large_data])
        combined_data = combined_data.sort_values('matrix_size')
        
        plt.plot(combined_data['matrix_size'], combined_data['execution_time'], 
                marker='o', label=f'{language} Line Multiplication')
    
    # Set exact x-ticks for all matrix sizes
    plt.xticks(all_sizes, [str(size) for size in all_sizes], rotation=45)
    
    plt.title('Line Multiplication: Full Range (Log Scale)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds) - Log Scale')
    plt.yscale('log')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'line_multiplication_full_range_log.png'))
    plt.close()

# Function to plot cache behavior for Line Multiplication across all sizes
def plot_line_multiplication_cache_full_range():
    all_sizes = standard_sizes + large_sizes
    
    # L1 Cache misses
    plt.figure(figsize=(14, 10))
    
    # Get standard Line Multiplication data for C++
    standard_data = avg_data[(avg_data['language'] == 'C++') & 
                           (avg_data['algorithm'] == 'Line Multiplication') &
                           (avg_data['matrix_size'].isin(standard_sizes))]
    
    # Get large sizes Line Multiplication data for C++
    large_data = avg_data[(avg_data['language'] == 'C++') & 
                         (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                         (avg_data['matrix_size'].isin(large_sizes))]
    
    # Combine the data
    combined_data = pd.concat([standard_data, large_data])
    combined_data = combined_data.sort_values('matrix_size')
    
    # Plot L1 cache misses
    plt.plot(combined_data['matrix_size'], combined_data['L1_DCM'], 
            marker='o', label='L1 Cache Misses')
    
    plt.xticks(all_sizes, [str(size) for size in all_sizes], rotation=45)
    
    plt.title('Line Multiplication: L1 Cache Misses (600-10240)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L1 Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'line_multiplication_L1_cache_full_range.png'))
    plt.close()
    
    # L2 Cache misses
    plt.figure(figsize=(14, 10))
    
    # Plot L2 cache misses
    plt.plot(combined_data['matrix_size'], combined_data['L2_DCM'], 
            marker='o', label='L2 Cache Misses')
    
    # Set exact x-ticks for all matrix sizes
    plt.xticks(all_sizes, [str(size) for size in all_sizes], rotation=45)
    
    plt.title('Line Multiplication: L2 Cache Misses (600-10240)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L2 Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'line_multiplication_L2_cache_full_range.png'))
    plt.close()
    
    # Combined L1 and L2 cache misses
    plt.figure(figsize=(14, 10))
    
    plt.plot(combined_data['matrix_size'], combined_data['L1_DCM'], 
            marker='o', label='L1 Cache Misses')
    plt.plot(combined_data['matrix_size'], combined_data['L2_DCM'], 
            marker='s', label='L2 Cache Misses')
    
    plt.xticks(all_sizes, [str(size) for size in all_sizes], rotation=45)
    
    plt.title('Line Multiplication: L1 vs L2 Cache Misses (600-10240)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'line_multiplication_cache_comparison_full_range.png'))
    plt.close()

# Function to compare Line Multiplication with Block Multiplication for large sizes
def plot_line_vs_block_large_sizes():
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        # Get Line Multiplication (large sizes) data
        line_data = avg_data[(avg_data['language'] == language) & 
                            (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                            (avg_data['matrix_size'].isin(large_sizes))]
        
        block_data = avg_data[(avg_data['language'] == language) & 
                             (avg_data['algorithm'] == 'Block Multiplication (large sizes)') &
                             (avg_data['block_size'] == 256.0) &
                             (avg_data['matrix_size'].isin(large_sizes))]
        
        plt.plot(line_data['matrix_size'], line_data['execution_time'], 
                marker='o', label=f'{language} Line Multiplication')
        plt.plot(block_data['matrix_size'], block_data['execution_time'], 
                marker='s', label=f'{language} Block Multiplication (256)')
    
    # Set exact x-ticks for large matrix sizes
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('Line vs Block Multiplication: Large Matrix Sizes (4096-10240)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'line_vs_block_large_sizes.png'))
    plt.close()

standard_sizes = [600, 1000, 1400, 1800, 2200, 2600, 3000]
large_sizes = [4096, 6144, 8192, 10240]
block_size = 256.0  

# Function to compare Line vs Block for standard matrix sizes
def plot_line_vs_block_standard_sizes():
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        # Get Line Multiplication data for standard sizes
        line_data = avg_data[(avg_data['language'] == language) & 
                            (avg_data['algorithm'] == 'Line Multiplication') &
                            (avg_data['matrix_size'].isin(standard_sizes))]
        
        # Get Block Multiplication data for standard sizes with block size 256
        block_data = avg_data[(avg_data['language'] == language) & 
                             (avg_data['algorithm'] == 'Block Multiplication') &
                             (avg_data['block_size'] == block_size) &
                             (avg_data['matrix_size'].isin(standard_sizes))]
        
        # Sort data by matrix size
        line_data = line_data.sort_values('matrix_size')
        block_data = block_data.sort_values('matrix_size')
        
        # Plot the data
        plt.plot(line_data['matrix_size'], line_data['execution_time'], 
                marker='o', linestyle='-', label=f'{language} Line Multiplication')
        plt.plot(block_data['matrix_size'], block_data['execution_time'], 
                marker='s', linestyle='--', label=f'{language} Block Multiplication (256)')
    
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('Line vs Block Multiplication: Standard Matrix Sizes (600-3000)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'line_vs_block_standard_sizes.png'))
    plt.close()

# Function to compare Line vs Block for large matrix sizes
def plot_line_vs_block_large_sizes():
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        # Get Line Multiplication data for large sizes
        line_data = avg_data[(avg_data['language'] == language) & 
                            (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                            (avg_data['matrix_size'].isin(large_sizes))]
        
        # Get Block Multiplication data for large sizes
        block_data = avg_data[(avg_data['language'] == language) & 
                             (avg_data['algorithm'] == 'Block Multiplication (large sizes)') &
                             (avg_data['block_size'] == block_size) &
                             (avg_data['matrix_size'].isin(large_sizes))]
        
        # Sort data by matrix size
        line_data = line_data.sort_values('matrix_size')
        block_data = block_data.sort_values('matrix_size')
        
        # Plot the data
        plt.plot(line_data['matrix_size'], line_data['execution_time'], 
                marker='o', linestyle='-', label=f'{language} Line Multiplication')
        plt.plot(block_data['matrix_size'], block_data['execution_time'], 
                marker='s', linestyle='--', label=f'{language} Block Multiplication (256)')
    
    # Set exact x-ticks for large matrix sizes
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('Line vs Block Multiplication: Large Matrix Sizes (4096-10240)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'line_vs_block_large_sizes.png'))
    plt.close()

# Function to compare cache behavior between Line and Block for standard sizes
def plot_cache_line_vs_block_standard_sizes():
    # L1 Cache misses
    plt.figure(figsize=(14, 10))
    
    # Get Line Multiplication data for standard sizes
    line_data = avg_data[(avg_data['language'] == 'C++') & 
                        (avg_data['algorithm'] == 'Line Multiplication') &
                        (avg_data['matrix_size'].isin(standard_sizes))]
    
    # Get Block Multiplication data for standard sizes
    block_data = avg_data[(avg_data['language'] == 'C++') & 
                         (avg_data['algorithm'] == 'Block Multiplication') &
                         (avg_data['block_size'] == block_size) &
                         (avg_data['matrix_size'].isin(standard_sizes))]
    
    # Sort data by matrix size
    line_data = line_data.sort_values('matrix_size')
    block_data = block_data.sort_values('matrix_size')
    
    # Plot L1 cache misses
    plt.plot(line_data['matrix_size'], line_data['L1_DCM'], 
            marker='o', linestyle='-', label='Line Multiplication L1')
    plt.plot(block_data['matrix_size'], block_data['L1_DCM'], 
            marker='s', linestyle='--', label='Block Multiplication L1 (256)')
    
    # Set exact x-ticks
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('L1 Cache Misses: Line vs Block (Standard Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L1 Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'line_vs_block_L1_standard.png'))
    plt.close()
    
    # L2 Cache misses
    plt.figure(figsize=(14, 10))
    
    # Plot L2 cache misses
    plt.plot(line_data['matrix_size'], line_data['L2_DCM'], 
            marker='o', linestyle='-', label='Line Multiplication L2')
    plt.plot(block_data['matrix_size'], block_data['L2_DCM'], 
            marker='s', linestyle='--', label='Block Multiplication L2 (256)')
    
    # Set exact x-ticks
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('L2 Cache Misses: Line vs Block (Standard Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L2 Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'line_vs_block_L2_standard.png'))
    plt.close()
    
    # Combined L1 and L2 plot
    plt.figure(figsize=(14, 10))
    
    plt.plot(line_data['matrix_size'], line_data['L1_DCM'], 
            marker='o', linestyle='-', label='Line Multiplication L1')
    plt.plot(line_data['matrix_size'], line_data['L2_DCM'], 
            marker='o', linestyle='-.', label='Line Multiplication L2')
    plt.plot(block_data['matrix_size'], block_data['L1_DCM'], 
            marker='s', linestyle='--', label='Block Multiplication L1 (256)')
    plt.plot(block_data['matrix_size'], block_data['L2_DCM'], 
            marker='s', linestyle=':', label='Block Multiplication L2 (256)')
    
    # Set exact x-ticks
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('Cache Misses: Line vs Block (Standard Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'line_vs_block_cache_standard.png'))
    plt.close()

# Function to compare cache behavior between Line and Block for large sizes
def plot_cache_line_vs_block_large_sizes():
    # L1 Cache misses
    plt.figure(figsize=(14, 10))
    
    # Get Line Multiplication data for large sizes
    line_data = avg_data[(avg_data['language'] == 'C++') & 
                        (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                        (avg_data['matrix_size'].isin(large_sizes))]
    
    # Get Block Multiplication data for large sizes
    block_data = avg_data[(avg_data['language'] == 'C++') & 
                         (avg_data['algorithm'] == 'Block Multiplication (large sizes)') &
                         (avg_data['block_size'] == block_size) &
                         (avg_data['matrix_size'].isin(large_sizes))]
    
    # Sort data by matrix size
    line_data = line_data.sort_values('matrix_size')
    block_data = block_data.sort_values('matrix_size')
    
    # Plot L1 cache misses
    plt.plot(line_data['matrix_size'], line_data['L1_DCM'], 
            marker='o', linestyle='-', label='Line Multiplication L1')
    plt.plot(block_data['matrix_size'], block_data['L1_DCM'], 
            marker='s', linestyle='--', label='Block Multiplication L1 (256)')
    
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('L1 Cache Misses: Line vs Block (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L1 Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'line_vs_block_L1_large.png'))
    plt.close()
    
    # L2 Cache misses
    plt.figure(figsize=(14, 10))
    
    # Plot L2 cache misses
    plt.plot(line_data['matrix_size'], line_data['L2_DCM'], 
            marker='o', linestyle='-', label='Line Multiplication L2')
    plt.plot(block_data['matrix_size'], block_data['L2_DCM'], 
            marker='s', linestyle='--', label='Block Multiplication L2 (256)')
    
    # Set exact x-ticks
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('L2 Cache Misses: Line vs Block (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L2 Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'line_vs_block_L2_large.png'))
    plt.close()
    
    # Combined L1 and L2 plot
    plt.figure(figsize=(14, 10))
    
    plt.plot(line_data['matrix_size'], line_data['L1_DCM'], 
            marker='o', linestyle='-', label='Line Multiplication L1')
    plt.plot(line_data['matrix_size'], line_data['L2_DCM'], 
            marker='o', linestyle='-.', label='Line Multiplication L2')
    plt.plot(block_data['matrix_size'], block_data['L1_DCM'], 
            marker='s', linestyle='--', label='Block Multiplication L1 (256)')
    plt.plot(block_data['matrix_size'], block_data['L2_DCM'], 
            marker='s', linestyle=':', label='Block Multiplication L2 (256)')
    
    # Set exact x-ticks
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('Cache Misses: Line vs Block (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'line_vs_block_cache_large.png'))
    plt.close()


standard_sizes = [600, 1000, 1400, 1800, 2200, 2600, 3000]
large_sizes = [4096, 6144, 8192, 10240]
block_size = 256.0  

# Function to compare Line vs Block for standard matrix sizes (execution time)
def plot_line_vs_block_time_standard_sizes():
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        # Get Line Multiplication data for standard sizes
        line_data = avg_data[(avg_data['language'] == language) & 
                            (avg_data['algorithm'] == 'Line Multiplication') &
                            (avg_data['matrix_size'].isin(standard_sizes))]
        
        # Get Block Multiplication data for standard sizes with block size 256
        block_data = avg_data[(avg_data['language'] == language) & 
                             (avg_data['algorithm'] == 'Block Multiplication') &
                             (avg_data['block_size'] == block_size) &
                             (avg_data['matrix_size'].isin(standard_sizes))]
        
        # Sort data by matrix size
        line_data = line_data.sort_values('matrix_size')
        block_data = block_data.sort_values('matrix_size')
        
        # Plot the data
        plt.plot(line_data['matrix_size'], line_data['execution_time'], 
                marker='o', linestyle='-', label=f'{language} Line Multiplication')
        plt.plot(block_data['matrix_size'], block_data['execution_time'], 
                marker='s', linestyle='--', label=f'{language} Block Multiplication (256)')
    
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('Line vs Block Multiplication: Standard Matrix Sizes (600-3000)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'line_vs_block_time_standard_sizes.png'))
    plt.close()

# Function to compare Line vs Block for large matrix sizes (execution time)
def plot_line_vs_block_time_large_sizes():
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        line_data = avg_data[(avg_data['language'] == language) & 
                            (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                            (avg_data['matrix_size'].isin(large_sizes))]
        
        block_data = avg_data[(avg_data['language'] == language) & 
                             (avg_data['algorithm'] == 'Block Multiplication (large sizes)') &
                             (avg_data['block_size'] == block_size) &
                             (avg_data['matrix_size'].isin(large_sizes))]
        
        line_data = line_data.sort_values('matrix_size')
        block_data = block_data.sort_values('matrix_size')
        
        plt.plot(line_data['matrix_size'], line_data['execution_time'], 
                marker='o', linestyle='-', label=f'{language} Line Multiplication')
        plt.plot(block_data['matrix_size'], block_data['execution_time'], 
                marker='s', linestyle='--', label=f'{language} Block Multiplication (256)')
    
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('Line vs Block Multiplication: Large Matrix Sizes (4096-10240)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'line_vs_block_time_large_sizes.png'))
    plt.close()


# plot_cpp_vs_java_time()
# plot_algo_comparison()
# plot_cache_efficiency()
# plot_block_size_impact()
# plot_time_vs_cache()
# plot_large_matrix_performance()
# plot_growth_analysis()

# Only generate the new Line Multiplication graphs
# print("Generating Line Multiplication full range graphs...")
# plot_line_multiplication_full_range()
# plot_line_multiplication_cache_full_range()
# plot_line_vs_block_large_sizes()
# print("Line Multiplication graphs have been generated successfully!")


# # Only generate Line vs Block Multiplication comparison graphs
# print("Generating Line vs Block Multiplication comparison graphs...")
# plot_line_vs_block_standard_sizes()
# plot_line_vs_block_large_sizes()
# plot_cache_line_vs_block_standard_sizes()
# plot_cache_line_vs_block_large_sizes()
# print("Line vs Block comparison graphs have been generated successfully!")


# Only generate Line vs Block Multiplication execution time comparison graphs
print("Generating Line vs Block Multiplication execution time comparisons...")
plot_line_vs_block_time_standard_sizes()
plot_line_vs_block_time_large_sizes()
print("Line vs Block execution time comparison graphs have been generated successfully!")

print("All graphs have been generated successfully!")