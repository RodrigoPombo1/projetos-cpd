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

plot_cpp_vs_java_time()
plot_algo_comparison()
plot_cache_efficiency()
plot_block_size_impact()
plot_time_vs_cache()
plot_large_matrix_performance()
plot_growth_analysis()

print("All graphs have been generated successfully!")