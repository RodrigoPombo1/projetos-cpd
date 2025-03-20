import pandas as pd
import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

GFLOPS_DIR = 'gflops'
if not os.path.exists(GFLOPS_DIR):
    os.makedirs(GFLOPS_DIR)

COMPARISON_DIR = os.path.join(GFLOPS_DIR, 'comparison')
SCALING_DIR = os.path.join(GFLOPS_DIR, 'scaling')
BLOCK_DIR = os.path.join(GFLOPS_DIR, 'block_size')

for directory in [COMPARISON_DIR, SCALING_DIR, BLOCK_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)

avg_data = pd.read_csv('average_time_and_cache_misses_aggregated_per_language_algorithm_matrix_size_and_block_size.csv')

plt.style.use('ggplot')
sns.set(style="whitegrid")
plt.rcParams.update({'font.size': 12})
plt.rcParams['figure.figsize'] = [12, 8]

standard_sizes = [600, 1000, 1400, 1800, 2200, 2600, 3000]
large_sizes = [4096, 6144, 8192, 10240]
all_sizes = standard_sizes + large_sizes
block_sizes = [128.0, 256.0, 512.0]

# Calculate GFLOPS for matrix multiplication
def calculate_gflops(matrix_size, execution_time):
    """Calculate GFLOPS for matrix multiplication of size N x N
    
    For matrix multiplication, the operation count is 2*N³ (N³ multiplications and N³ additions)
    """
    operations = 2 * (matrix_size ** 3) 
    gflops = operations / (execution_time * 1e9)  
    return gflops

avg_data['gflops'] = avg_data.apply(
    lambda row: calculate_gflops(row['matrix_size'], row['execution_time']), 
    axis=1
)

def format_gflops(x, pos):
    return f'{x:.2f}'

# 1. Algorithm Comparison - GFLOPS for standard matrix sizes
def plot_algorithm_gflops_comparison():
    standard_algos = ['Multiplication', 'Line Multiplication', 'Block Multiplication']
    
    for language in ['C++', 'Java']:
        plt.figure(figsize=(14, 10))
        
        data = avg_data[(avg_data['language'] == language) & 
                        (avg_data['matrix_size'].isin(standard_sizes))]
        
        for algo in standard_algos:
            if algo == 'Block Multiplication':
                for block_size in sorted(data[data['algorithm'] == algo]['block_size'].unique()):
                    if pd.isna(block_size):
                        continue
                    
                    block_data = data[(data['algorithm'] == algo) & 
                                     (data['block_size'] == block_size)]
                    
                    plt.plot(block_data['matrix_size'], block_data['gflops'], 
                            marker='o', linestyle='-', 
                            label=f'{algo} (Block Size: {int(block_size)})')
            else:
                algo_data = data[data['algorithm'] == algo]
                plt.plot(algo_data['matrix_size'], algo_data['gflops'], 
                        marker='o', linestyle='-', label=algo)
        
        plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
        
        plt.title(f'GFLOPS Comparison by Algorithm - {language}')
        plt.xlabel('Matrix Size')
        plt.ylabel('GFLOPS')
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(COMPARISON_DIR, f'gflops_comparison_{language.replace("+", "p")}.png'))
        plt.close()

# 2. C++ vs Java GFLOPS Comparison for each algorithm
def plot_language_gflops_comparison():
    standard_algos = ['Multiplication', 'Line Multiplication']
    
    for algo in standard_algos:
        plt.figure(figsize=(14, 10))
        
        for language in ['C++', 'Java']:
            algo_data = avg_data[(avg_data['language'] == language) & 
                                (avg_data['algorithm'] == algo) &
                                (avg_data['matrix_size'].isin(standard_sizes))]
            
            plt.plot(algo_data['matrix_size'], algo_data['gflops'], 
                    marker='o', linestyle='-', label=language)
        
        plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
        
        plt.title(f'GFLOPS Comparison: C++ vs Java - {algo}')
        plt.xlabel('Matrix Size')
        plt.ylabel('GFLOPS')
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(COMPARISON_DIR, f'gflops_language_comparison_{algo.replace(" ", "_")}.png'))
        plt.close()
    
    plt.figure(figsize=(14, 10))
    
    block_size = 256.0
    
    for language in ['C++', 'Java']:
        block_data = avg_data[(avg_data['language'] == language) & 
                             (avg_data['algorithm'] == 'Block Multiplication') &
                             (avg_data['block_size'] == block_size) &
                             (avg_data['matrix_size'].isin(standard_sizes))]
        
        plt.plot(block_data['matrix_size'], block_data['gflops'], 
                marker='o', linestyle='-', label=f'{language} (Block Size: {int(block_size)})')
    
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('GFLOPS Comparison: C++ vs Java - Block Multiplication')
    plt.xlabel('Matrix Size')
    plt.ylabel('GFLOPS')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'gflops_language_comparison_Block_Multiplication.png'))
    plt.close()

# 3. GFLOPS Scaling with Matrix Size
def plot_gflops_scaling():
    for language in ['C++', 'Java']:
        plt.figure(figsize=(14, 10))
        
        data = avg_data[avg_data['language'] == language]
        
        standard_algos = ['Multiplication', 'Line Multiplication']
        block_algo = 'Block Multiplication'
        large_block_algo = 'Block Multiplication (large sizes)'
        
        for algo in standard_algos:
            algo_data = data[data['algorithm'] == algo]
            combined_data = []
            
            if algo_data['matrix_size'].isin(standard_sizes).any():
                standard_data = algo_data[algo_data['matrix_size'].isin(standard_sizes)]
                combined_data.append(standard_data)
            
            if len(combined_data) > 0:
                combined_data = pd.concat(combined_data)
                plt.plot(combined_data['matrix_size'], combined_data['gflops'], 
                        marker='o', linestyle='-', label=algo)
        
        for block_size in block_sizes:
            if data[(data['algorithm'] == block_algo) & 
                   (data['block_size'] == block_size) &
                   (data['matrix_size'].isin(standard_sizes))].shape[0] > 0:
                
                standard_block_data = data[(data['algorithm'] == block_algo) & 
                                         (data['block_size'] == block_size) &
                                         (data['matrix_size'].isin(standard_sizes))]
                
                large_block_data = data[(data['algorithm'] == large_block_algo) & 
                                      (data['block_size'] == block_size) &
                                      (data['matrix_size'].isin(large_sizes))]
                
                if standard_block_data.shape[0] > 0 and large_block_data.shape[0] > 0:
                    combined_block_data = pd.concat([standard_block_data, large_block_data])
                    plt.plot(combined_block_data['matrix_size'], combined_block_data['gflops'], 
                            marker='o', linestyle='-', label=f'Block Size: {int(block_size)}')
                elif standard_block_data.shape[0] > 0:
                    plt.plot(standard_block_data['matrix_size'], standard_block_data['gflops'], 
                            marker='o', linestyle='-', label=f'Block Size: {int(block_size)}')
                elif large_block_data.shape[0] > 0:
                    plt.plot(large_block_data['matrix_size'], large_block_data['gflops'], 
                            marker='o', linestyle='-', label=f'Block Size: {int(block_size)} (Large)')
        
        visible_sizes = sorted(list(set(data['matrix_size'].unique()) & set(all_sizes)))
        plt.xticks(visible_sizes, [str(size) for size in visible_sizes])
        
        plt.title(f'GFLOPS Scaling with Matrix Size - {language}')
        plt.xlabel('Matrix Size')
        plt.ylabel('GFLOPS')
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(SCALING_DIR, f'gflops_scaling_{language.replace("+", "p")}.png'))
        plt.close()

# 4. Block Size Impact on GFLOPS
def plot_block_size_impact():
    for language in ['C++', 'Java']:
        plt.figure(figsize=(14, 10))
        
        block_data = avg_data[(avg_data['language'] == language) & 
                             (avg_data['algorithm'] == 'Block Multiplication') &
                             (avg_data['matrix_size'].isin(standard_sizes))]
        
        for matrix_size in standard_sizes:
            size_data = block_data[block_data['matrix_size'] == matrix_size]
            
            if size_data.shape[0] > 0:
                plt.plot(size_data['block_size'], size_data['gflops'], 
                        marker='o', linestyle='-', label=f'Matrix Size: {matrix_size}')
        
        visible_block_sizes = sorted(list(set(block_data['block_size'].unique()) & set(block_sizes)))
        plt.xticks(visible_block_sizes, [str(int(size)) for size in visible_block_sizes])
        
        plt.title(f'Impact of Block Size on GFLOPS - {language} (Standard Sizes)')
        plt.xlabel('Block Size')
        plt.ylabel('GFLOPS')
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(BLOCK_DIR, f'block_size_impact_standard_{language.replace("+", "p")}.png'))
        plt.close()
        
        plt.figure(figsize=(14, 10))
        
        large_block_data = avg_data[(avg_data['language'] == language) & 
                                   (avg_data['algorithm'] == 'Block Multiplication (large sizes)') &
                                   (avg_data['matrix_size'].isin(large_sizes))]
        
        for matrix_size in large_sizes:
            size_data = large_block_data[large_block_data['matrix_size'] == matrix_size]
            
            if size_data.shape[0] > 0:
                plt.plot(size_data['block_size'], size_data['gflops'], 
                        marker='o', linestyle='-', label=f'Matrix Size: {matrix_size}')
        
        visible_block_sizes = sorted(list(set(large_block_data['block_size'].unique()) & set(block_sizes)))
        plt.xticks(visible_block_sizes, [str(int(size)) for size in visible_block_sizes])
        
        plt.title(f'Impact of Block Size on GFLOPS - {language} (Large Sizes)')
        plt.xlabel('Block Size')
        plt.ylabel('GFLOPS')
        plt.grid(True)
        plt.legend()
        plt.tight_layout()
        plt.savefig(os.path.join(BLOCK_DIR, f'block_size_impact_large_{language.replace("+", "p")}.png'))
        plt.close()

# 5. Best Performing Configuration
def plot_best_gflops():
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        best_gflops_list = []
        
        all_sizes = standard_sizes + large_sizes
        
        for size in all_sizes:
            size_data = avg_data[(avg_data['language'] == language) & 
                                (avg_data['matrix_size'] == size)]
            
            if size_data.shape[0] > 0:
                max_gflops_row = size_data.loc[size_data['gflops'].idxmax()]
                
                best_gflops_list.append({
                    'matrix_size': size,
                    'gflops': max_gflops_row['gflops'],
                    'algorithm': max_gflops_row['algorithm'],
                    'block_size': max_gflops_row['block_size']
                })
        
        best_gflops = pd.DataFrame(best_gflops_list)
        
        if not best_gflops.empty:
            plt.plot(best_gflops['matrix_size'], best_gflops['gflops'], 
                    marker='o', linestyle='-', label=language)
    
    visible_sizes = []
    for language in ['C++', 'Java']:
        lang_data = avg_data[avg_data['language'] == language]
        visible_sizes.extend(list(set(lang_data['matrix_size'].unique()) & set(all_sizes)))
    visible_sizes = sorted(list(set(visible_sizes)))
    plt.xticks(visible_sizes, [str(size) for size in visible_sizes])
    
    plt.title('Best GFLOPS Performance by Matrix Size')
    plt.xlabel('Matrix Size')
    plt.ylabel('GFLOPS')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'best_gflops_performance.png'))
    plt.close()
    
    for language in ['C++', 'Java']:
        best_config_list = []
        
        for size in all_sizes:
            size_data = avg_data[(avg_data['language'] == language) & 
                                (avg_data['matrix_size'] == size)]
            
            if size_data.shape[0] > 0:
                max_gflops_row = size_data.loc[size_data['gflops'].idxmax()]
                
                algorithm = max_gflops_row['algorithm']
                block_size = max_gflops_row['block_size']
                gflops = max_gflops_row['gflops']
                
                if pd.isna(block_size):
                    block_info = 'N/A'
                else:
                    block_info = str(int(block_size))
                
                best_config_list.append({
                    'Matrix Size': size,
                    'Algorithm': algorithm,
                    'Block Size': block_info,
                    'GFLOPS': f'{gflops:.4f}'
                })
        
        best_config = pd.DataFrame(best_config_list)
        
        if not best_config.empty:
            best_config.to_csv(os.path.join(COMPARISON_DIR, f'best_config_{language.replace("+", "p")}.csv'), index=False)

# 6. GFLOPS comparison: Multiplication vs Line Multiplication
def plot_mult_vs_line_gflops():
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        for algo in ['Multiplication', 'Line Multiplication']:
            algo_data = avg_data[(avg_data['language'] == language) & 
                                (avg_data['algorithm'] == algo) &
                                (avg_data['matrix_size'].isin(standard_sizes))]
            
            algo_data = algo_data.sort_values('matrix_size')
            
            plt.plot(algo_data['matrix_size'], algo_data['gflops'], 
                    marker='o', linestyle='-', label=f'{language} - {algo}')
    
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('GFLOPS Comparison: Multiplication vs Line Multiplication')
    plt.xlabel('Matrix Size')
    plt.ylabel('GFLOPS')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'gflops_mult_vs_line.png'))
    plt.close()

# 7. GFLOPS comparison: Line Multiplication vs Block Multiplication
def plot_line_vs_block_gflops():
    plt.figure(figsize=(14, 10))
    
    for language in ['C++', 'Java']:
        line_data = avg_data[(avg_data['language'] == language) & 
                           (avg_data['algorithm'] == 'Line Multiplication') &
                           (avg_data['matrix_size'].isin(standard_sizes))]
        
        line_data = line_data.sort_values('matrix_size')
        
        plt.plot(line_data['matrix_size'], line_data['gflops'], 
                marker='o', linestyle='-', label=f'{language} - Line Multiplication')
        
        for matrix_size in standard_sizes:
            block_data = avg_data[(avg_data['language'] == language) & 
                                (avg_data['algorithm'] == 'Block Multiplication') &
                                (avg_data['matrix_size'] == matrix_size)]
            
            if block_data.shape[0] > 0:
                best_block = block_data.loc[block_data['gflops'].idxmax()]
                
                if 'best_block_sizes' not in locals():
                    best_block_sizes = {}
                
                if language not in best_block_sizes:
                    best_block_sizes[language] = {'matrix_size': [], 'gflops': [], 'block_size': []}
                
                best_block_sizes[language]['matrix_size'].append(matrix_size)
                best_block_sizes[language]['gflops'].append(best_block['gflops'])
                best_block_sizes[language]['block_size'].append(best_block['block_size'])
        
        if 'best_block_sizes' in locals() and language in best_block_sizes:
            sorted_indices = np.argsort(best_block_sizes[language]['matrix_size'])
            matrix_sizes = [best_block_sizes[language]['matrix_size'][i] for i in sorted_indices]
            gflops = [best_block_sizes[language]['gflops'][i] for i in sorted_indices]
            
            plt.plot(matrix_sizes, gflops, 
                    marker='s', linestyle='--', 
                    label=f'{language} - Best Block Multiplication')
    
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('GFLOPS Comparison: Line Multiplication vs Best Block Multiplication')
    plt.xlabel('Matrix Size')
    plt.ylabel('GFLOPS')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(COMPARISON_DIR, 'gflops_line_vs_block.png'))
    plt.close()

# Run all plotting functions
#plot_algorithm_gflops_comparison()
#plot_language_gflops_comparison()
#plot_gflops_scaling()
#plot_block_size_impact()
#plot_best_gflops()
plot_mult_vs_line_gflops() 
plot_line_vs_block_gflops() 

print("All GFLOPS analysis graphs have been generated successfully!")