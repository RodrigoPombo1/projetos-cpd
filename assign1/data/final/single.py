import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

SINGLE_CORE_DIR = 'single_core'
if not os.path.exists(SINGLE_CORE_DIR):
    os.makedirs(SINGLE_CORE_DIR)

EXEC_TIME_DIR = os.path.join(SINGLE_CORE_DIR, 'execution_time')
CACHE_DIR = os.path.join(SINGLE_CORE_DIR, 'cache')

for directory in [EXEC_TIME_DIR, CACHE_DIR]:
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
single_core_algos = ['Multiplication', 'Line Multiplication']

def plot_single_core_comparison():
    for language in ['C++', 'Java']:
        data = avg_data[(avg_data['language'] == language) & 
                        (avg_data['algorithm'].isin(single_core_algos)) &
                        (avg_data['matrix_size'].isin(standard_sizes))]
        
        plt.figure()
        for algo in single_core_algos:
            algo_data = data[data['algorithm'] == algo]
            plt.plot(algo_data['matrix_size'], algo_data['execution_time'], 
                    marker='o', label=algo)
        
        plt.title(f'Single-Core Algorithms Comparison - {language}')
        plt.xlabel('Matrix Size')
        plt.ylabel('Execution Time (seconds)')
        plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
        plt.legend()
        plt.grid(True)
        plt.tight_layout()
        plt.savefig(os.path.join(EXEC_TIME_DIR, f'single_core_comparison_{language.replace("+", "p")}.png'))
        plt.close()

# 2. Compare execution time across languages
def plot_cross_language_comparison():
    plt.figure()
    
    for language in ['C++', 'Java']:
        for algo in single_core_algos:
            algo_data = avg_data[(avg_data['language'] == language) & 
                                (avg_data['algorithm'] == algo) &
                                (avg_data['matrix_size'].isin(standard_sizes))]
            
            plt.plot(algo_data['matrix_size'], algo_data['execution_time'], 
                    marker='o', label=f'{language} - {algo}')
    
    plt.title('Single-Core Algorithms: C++ vs Java')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'single_core_cross_language.png'))
    plt.close()

# 3. Compare cache misses between Multiplication and Line Multiplication (C++ only)
def plot_cache_comparison():
    cpp_data = avg_data[(avg_data['language'] == 'C++') &
                       (avg_data['algorithm'].isin(single_core_algos)) &
                       (avg_data['matrix_size'].isin(standard_sizes))]
    
    # L1 Cache Misses
    plt.figure()
    for algo in single_core_algos:
        algo_data = cpp_data[cpp_data['algorithm'] == algo]
        plt.plot(algo_data['matrix_size'], algo_data['L1_DCM'], 
                marker='o', label=algo)
    
    plt.title('L1 Cache Misses: Single-Core Algorithms (C++)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L1 Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'L1_cache_single_core_comparison.png'))
    plt.close()
    
    # L2 Cache Misses
    plt.figure()
    for algo in single_core_algos:
        algo_data = cpp_data[cpp_data['algorithm'] == algo]
        plt.plot(algo_data['matrix_size'], algo_data['L2_DCM'], 
                marker='o', label=algo)
    
    plt.title('L2 Cache Misses: Single-Core Algorithms (C++)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L2 Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'L2_cache_single_core_comparison.png'))
    plt.close()

# 4. Compare execution time growth with matrix size (log scale)
def plot_growth_analysis():
    plt.figure()
    
    for language in ['C++', 'Java']:
        for algo in single_core_algos:
            # Filter data
            algo_data = avg_data[(avg_data['language'] == language) & 
                                (avg_data['algorithm'] == algo) &
                                (avg_data['matrix_size'].isin(standard_sizes))]
            
            plt.plot(algo_data['matrix_size'], algo_data['execution_time'], 
                    marker='o', label=f'{language} - {algo}')
    
    plt.title('Execution Time Growth: Single-Core Algorithms')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds) - Log Scale')
    plt.yscale('log')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'single_core_growth_log_scale.png'))
    plt.close()

# 5. Execution time vs Cache misses correlation (C++ only)
def plot_time_vs_cache():
    cpp_data = avg_data[(avg_data['language'] == 'C++') &
                       (avg_data['algorithm'].isin(single_core_algos)) &
                       (avg_data['matrix_size'].isin(standard_sizes))]
    
    # Execution Time vs L1 Cache Misses
    plt.figure()
    for algo in single_core_algos:
        algo_data = cpp_data[cpp_data['algorithm'] == algo]
        plt.scatter(algo_data['L1_DCM'], algo_data['execution_time'], 
                  label=algo, alpha=0.7, s=100)
    
    plt.title('Execution Time vs L1 Cache Misses: Single-Core Algorithms')
    plt.xlabel('L1 Cache Misses')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().xaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'time_vs_L1_cache_single_core.png'))
    plt.close()
    
    # Execution Time vs L2 Cache Misses
    plt.figure()
    for algo in single_core_algos:
        algo_data = cpp_data[cpp_data['algorithm'] == algo]
        plt.scatter(algo_data['L2_DCM'], algo_data['execution_time'], 
                  label=algo, alpha=0.7, s=100)
    
    plt.title('Execution Time vs L2 Cache Misses: Single-Core Algorithms')
    plt.xlabel('L2 Cache Misses')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().xaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'time_vs_L2_cache_single_core.png'))
    plt.close()

# 6. Performance improvement ratio (Multiplication vs Line Multiplication)
def plot_improvement_ratio():
    plt.figure()
    
    for language in ['C++', 'Java']:
        # Get data for both algorithms
        mult_data = avg_data[(avg_data['language'] == language) & 
                           (avg_data['algorithm'] == 'Multiplication') &
                           (avg_data['matrix_size'].isin(standard_sizes))]
        
        line_data = avg_data[(avg_data['language'] == language) & 
                           (avg_data['algorithm'] == 'Line Multiplication') &
                           (avg_data['matrix_size'].isin(standard_sizes))]
        
        # Calculate improvement ratio
        improvement_data = pd.merge(mult_data, line_data, 
                                   on='matrix_size', 
                                   suffixes=('_mult', '_line'))
        
        improvement_data['ratio'] = improvement_data['execution_time_mult'] / improvement_data['execution_time_line']
        
        plt.plot(improvement_data['matrix_size'], improvement_data['ratio'], 
                marker='o', label=language)
    
    plt.title('Performance Improvement Ratio: Multiplication vs Line Multiplication')
    plt.xlabel('Matrix Size')
    plt.ylabel('Speedup Ratio (Multiplication Time / Line Multiplication Time)')
    plt.axhline(y=1, color='gray', linestyle='--', alpha=0.7)
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'single_core_improvement_ratio.png'))
    plt.close()


# 7. Cross-cache comparison (L1 vs L2)
def plot_cross_cache_comparison():
    # Cache data only available for C++
    cpp_data = avg_data[(avg_data['language'] == 'C++') &
                       (avg_data['algorithm'].isin(single_core_algos)) &
                       (avg_data['matrix_size'].isin(standard_sizes))]
    
    # Plot L1 and L2 cache misses for both algorithms
    plt.figure(figsize=(14, 10))
    
    for algo in single_core_algos:
        algo_data = cpp_data[cpp_data['algorithm'] == algo]
        plt.plot(algo_data['matrix_size'], algo_data['L1_DCM'], 
                marker='o', linestyle='-', label=f'{algo} - L1 Cache')
        plt.plot(algo_data['matrix_size'], algo_data['L2_DCM'], 
                marker='s', linestyle='--', label=f'{algo} - L2 Cache')
    
    plt.title('L1 vs L2 Cache Misses: Single-Core Algorithms (C++)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'cross_cache_comparison.png'))
    plt.close()

def plot_large_block_multiplication_cache_comparison():
    """Plot L1 and L2 cache misses for Block Multiplication with large matrix sizes"""
    # Define large matrix sizes
    large_sizes = [4096, 6144, 8192, 10240]
    
    block_data = avg_data[(avg_data['language'] == 'C++') &
                         (avg_data['algorithm'] == 'Block Multiplication (large sizes)') &
                         (avg_data['matrix_size'].isin(large_sizes))]
    
    block_sizes = sorted(block_data['block_size'].unique())
    
    plt.figure(figsize=(14, 10))
    
    l1_style = '-'
    l2_style = '--'
    markers = ['o', 's', '^', 'D']
    
    for i, block_size in enumerate(block_sizes):
        if pd.isna(block_size):
            continue
            
        size_data = block_data[block_data['block_size'] == block_size]
        
        # Plot L1 cache misses
        plt.plot(size_data['matrix_size'], size_data['L1_DCM'], 
                marker=markers[i % len(markers)], linestyle=l1_style, 
                label=f'Block Size {int(block_size)} - L1 Cache')
        
        # Plot L2 cache misses
        plt.plot(size_data['matrix_size'], size_data['L2_DCM'], 
                marker=markers[i % len(markers)], linestyle=l2_style, 
                label=f'Block Size {int(block_size)} - L2 Cache')
    
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('L1 vs L2 Cache Misses: Block Multiplication (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Cache Misses')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache_misses))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(CACHE_DIR, 'large_block_multiplication_cache_comparison.png'))
    plt.close()

def plot_cpp_vs_java_large_block_multiplication():
    """Compare C++ vs Java execution times for Block Multiplication with large matrix sizes"""
    large_sizes = [4096, 6144, 8192, 10240]
    
    large_data = avg_data[
        (avg_data['algorithm'] == 'Block Multiplication (large sizes)') &
        (avg_data['matrix_size'].isin(large_sizes))
    ]
    
    plt.figure(figsize=(14, 10))
    
    line_styles = ['-', '--', '-.', ':']
    markers = ['o', 's', '^', 'D']
    
    # For each language and block size
    for i, language in enumerate(['C++', 'Java']):
        lang_data = large_data[large_data['language'] == language]
        
        for j, block_size in enumerate(sorted(lang_data['block_size'].unique())):
            if pd.isna(block_size):
                continue
                
            block_data = lang_data[lang_data['block_size'] == block_size]
            
            block_data = block_data.sort_values('matrix_size')
            
            plt.plot(block_data['matrix_size'], block_data['execution_time'], 
                    marker=markers[j % len(markers)], 
                    linestyle=line_styles[j % len(line_styles)], 
                    label=f'{language} - Block Size {int(block_size)}')
    
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('C++ vs Java: Block Multiplication Execution Time (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'cpp_vs_java_large_block_multiplication.png'))
    plt.close()

#plot_single_core_comparison()
#plot_cross_language_comparison()
#plot_cache_comparison()
#plot_growth_analysis()
#plot_time_vs_cache()
#plot_improvement_ratio()
#plot_cross_cache_comparison()
#plot_large_block_multiplication_cache_comparison()
plot_cpp_vs_java_large_block_multiplication()

print("All single-core comparison graphs have been generated successfully!")