import pandas as pd
import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

PARALLEL_DIR = 'parallel'
if not os.path.exists(PARALLEL_DIR):
    os.makedirs(PARALLEL_DIR)

MFLOPS_DIR = os.path.join(PARALLEL_DIR, 'mflops')
SPEEDUP_DIR = os.path.join(PARALLEL_DIR, 'speedup')
EFFICIENCY_DIR = os.path.join(PARALLEL_DIR, 'efficiency')
EXEC_TIME_DIR = os.path.join(PARALLEL_DIR, 'execution_time')

for directory in [MFLOPS_DIR, SPEEDUP_DIR, EFFICIENCY_DIR, EXEC_TIME_DIR]:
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

parallel_algos = [
    'Line Multiplication MultiCore Listing 1',
    'Line Multiplication MultiCore Listing 2'
]

parallel_algos_large = [
    'Line Multiplication MultiCore Listing 1 (large sizes)',
    'Line Multiplication MultiCore Listing 2 (large sizes)'
]

NUM_CORES = 8  

def format_time(x, pos):
    return f'{x:.2f}s'

def format_mflops(x, pos):
    if x < 1000:
        return f'{x:.0f}'
    else:
        return f'{x/1000:.1f}k'

# Calculate MFlops for matrix multiplication
def calculate_mflops(matrix_size, execution_time):
    """Calculate MFlops for matrix multiplication of size N x N
    
    For matrix multiplication, the operation count is 2*N³ (N³ multiplications and N³ additions)
    """
    operations = 2 * (matrix_size ** 3)  
    mflops = operations / (execution_time * 1e6) 
    return mflops

avg_data['mflops'] = avg_data.apply(
    lambda row: calculate_mflops(row['matrix_size'], row['execution_time']), 
    axis=1
)

# 1. Execution Time Comparison between MultiCore implementations
def plot_execution_time_comparison():
    # Standard sizes
    plt.figure(figsize=(14, 10))
    
    # Filter data for C++ and multicore algorithms
    for algo in parallel_algos:
        algo_data = avg_data[(avg_data['language'] == 'C++') & 
                            (avg_data['algorithm'] == algo) &
                            (avg_data['matrix_size'].isin(standard_sizes))]
        
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['execution_time'], 
                marker='o', linestyle='-', label=algo)
    
    seq_data = avg_data[(avg_data['language'] == 'C++') & 
                       (avg_data['algorithm'] == 'Line Multiplication') &
                       (avg_data['matrix_size'].isin(standard_sizes))]
    
    seq_data = seq_data.sort_values('matrix_size')
    
    plt.plot(seq_data['matrix_size'], seq_data['execution_time'], 
            marker='s', linestyle='--', label='Line Multiplication (Sequential)')
    
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('Execution Time: MultiCore Implementations (Standard Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'multicore_exec_time_standard.png'))
    plt.close()
    
    plt.figure(figsize=(14, 10))
    
    # Filter data for C++ and multicore algorithms (large sizes)
    for algo in parallel_algos_large:
        algo_data = avg_data[(avg_data['language'] == 'C++') & 
                            (avg_data['algorithm'] == algo) &
                            (avg_data['matrix_size'].isin(large_sizes))]
        
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['execution_time'], 
                marker='o', linestyle='-', label=algo.replace(' (large sizes)', ''))
    
    # Add sequential Line Multiplication (large sizes) for comparison
    seq_data = avg_data[(avg_data['language'] == 'C++') & 
                       (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                       (avg_data['matrix_size'].isin(large_sizes))]
    
    seq_data = seq_data.sort_values('matrix_size')
    
    plt.plot(seq_data['matrix_size'], seq_data['execution_time'], 
            marker='s', linestyle='--', label='Line Multiplication (Sequential)')
    
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('Execution Time: MultiCore Implementations (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Execution Time (seconds)')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'multicore_exec_time_large.png'))
    plt.close()

# 2. MFlops Comparison
def plot_mflops_comparison():
    plt.figure(figsize=(14, 10))
    
    # Filter data for C++ and multicore algorithms
    for algo in parallel_algos:
        algo_data = avg_data[(avg_data['language'] == 'C++') & 
                            (avg_data['algorithm'] == algo) &
                            (avg_data['matrix_size'].isin(standard_sizes))]
        
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['mflops'], 
                marker='o', linestyle='-', label=algo)
    
    # Add sequential Line Multiplication for comparison
    seq_data = avg_data[(avg_data['language'] == 'C++') & 
                       (avg_data['algorithm'] == 'Line Multiplication') &
                       (avg_data['matrix_size'].isin(standard_sizes))]
    
    seq_data = seq_data.sort_values('matrix_size')
    
    plt.plot(seq_data['matrix_size'], seq_data['mflops'], 
            marker='s', linestyle='--', label='Line Multiplication (Sequential)')
    
    # Set exact x-ticks
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('MFlops: MultiCore Implementations (Standard Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('MFlops')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_mflops))
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(MFLOPS_DIR, 'multicore_mflops_standard.png'))
    plt.close()
    
    plt.figure(figsize=(14, 10))
    
    # Filter data for C++ and multicore algorithms (large sizes)
    for algo in parallel_algos_large:
        algo_data = avg_data[(avg_data['language'] == 'C++') & 
                            (avg_data['algorithm'] == algo) &
                            (avg_data['matrix_size'].isin(large_sizes))]
        
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['mflops'], 
                marker='o', linestyle='-', label=algo.replace(' (large sizes)', ''))
    
    # Add sequential Line Multiplication (large sizes) for comparison
    seq_data = avg_data[(avg_data['language'] == 'C++') & 
                       (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                       (avg_data['matrix_size'].isin(large_sizes))]
    
    seq_data = seq_data.sort_values('matrix_size')
    
    plt.plot(seq_data['matrix_size'], seq_data['mflops'], 
            marker='s', linestyle='--', label='Line Multiplication (Sequential)')
    
    # Set exact x-ticks
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('MFlops: MultiCore Implementations (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('MFlops')
    plt.gca().yaxis.set_major_formatter(FuncFormatter(format_mflops))
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(MFLOPS_DIR, 'multicore_mflops_large.png'))
    plt.close()

# 3. Speedup Analysis
def plot_speedup_analysis():
    speedup_data_standard = []
    
    for size in standard_sizes:
        seq_time = avg_data[(avg_data['language'] == 'C++') & 
                          (avg_data['algorithm'] == 'Line Multiplication') &
                          (avg_data['matrix_size'] == size)]['execution_time'].values
        
        if len(seq_time) > 0:
            seq_time = seq_time[0]
            
            # Calculate speedup for each parallel algorithm
            for algo in parallel_algos:
                par_time = avg_data[(avg_data['language'] == 'C++') & 
                                  (avg_data['algorithm'] == algo) &
                                  (avg_data['matrix_size'] == size)]['execution_time'].values
                
                if len(par_time) > 0:
                    par_time = par_time[0]
                    speedup = seq_time / par_time
                    
                    speedup_data_standard.append({
                        'matrix_size': size,
                        'algorithm': algo,
                        'speedup': speedup
                    })
    
    speedup_df_standard = pd.DataFrame(speedup_data_standard)
    
    plt.figure(figsize=(14, 10))
    
    for algo in parallel_algos:
        algo_data = speedup_df_standard[speedup_df_standard['algorithm'] == algo]
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['speedup'], 
                marker='o', linestyle='-', label=algo)
    
    # Set exact x-ticks
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    # Draw line at speedup = 1 (no speedup)
    plt.axhline(y=1.0, color='gray', linestyle='--', alpha=0.7)
    
    # Draw line at ideal speedup (number of cores)
    plt.axhline(y=NUM_CORES, color='green', linestyle='--', alpha=0.7, label=f'Ideal Speedup ({NUM_CORES} cores)')
    
    plt.title('Speedup: MultiCore vs Sequential (Standard Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Speedup (Sequential Time / Parallel Time)')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(SPEEDUP_DIR, 'multicore_speedup_standard.png'))
    plt.close()
    
    speedup_data_large = []
    
    for size in large_sizes:
        # Get sequential execution time
        seq_time = avg_data[(avg_data['language'] == 'C++') & 
                          (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                          (avg_data['matrix_size'] == size)]['execution_time'].values
        
        if len(seq_time) > 0:
            seq_time = seq_time[0]
            
            # Calculate speedup for each parallel algorithm
            for algo in parallel_algos_large:
                par_time = avg_data[(avg_data['language'] == 'C++') & 
                                  (avg_data['algorithm'] == algo) &
                                  (avg_data['matrix_size'] == size)]['execution_time'].values
                
                if len(par_time) > 0:
                    par_time = par_time[0]
                    speedup = seq_time / par_time
                    
                    speedup_data_large.append({
                        'matrix_size': size,
                        'algorithm': algo,
                        'speedup': speedup
                    })
    
    speedup_df_large = pd.DataFrame(speedup_data_large)
    
    plt.figure(figsize=(14, 10))
    
    for algo in parallel_algos_large:
        algo_data = speedup_df_large[speedup_df_large['algorithm'] == algo]
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['speedup'], 
                marker='o', linestyle='-', label=algo.replace(' (large sizes)', ''))
    
    # Set exact x-ticks
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    # Draw line at speedup = 1 (no speedup)
    plt.axhline(y=1.0, color='gray', linestyle='--', alpha=0.7)
    
    # Draw line at ideal speedup (number of cores)
    plt.axhline(y=NUM_CORES, color='green', linestyle='--', alpha=0.7, label=f'Ideal Speedup ({NUM_CORES} cores)')
    
    plt.title('Speedup: MultiCore vs Sequential (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Speedup (Sequential Time / Parallel Time)')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(SPEEDUP_DIR, 'multicore_speedup_large.png'))
    plt.close()

# 4. Efficiency Analysis (Speedup / Number of cores)
def plot_efficiency_analysis():
    efficiency_data_standard = []
    
    for size in standard_sizes:
        # Get sequential execution time
        seq_time = avg_data[(avg_data['language'] == 'C++') & 
                          (avg_data['algorithm'] == 'Line Multiplication') &
                          (avg_data['matrix_size'] == size)]['execution_time'].values
        
        if len(seq_time) > 0:
            seq_time = seq_time[0]
            
            for algo in parallel_algos:
                par_time = avg_data[(avg_data['language'] == 'C++') & 
                                  (avg_data['algorithm'] == algo) &
                                  (avg_data['matrix_size'] == size)]['execution_time'].values
                
                if len(par_time) > 0:
                    par_time = par_time[0]
                    speedup = seq_time / par_time
                    efficiency = speedup / NUM_CORES
                    
                    efficiency_data_standard.append({
                        'matrix_size': size,
                        'algorithm': algo,
                        'efficiency': efficiency
                    })
    
    efficiency_df_standard = pd.DataFrame(efficiency_data_standard)
    
    plt.figure(figsize=(14, 10))
    
    for algo in parallel_algos:
        algo_data = efficiency_df_standard[efficiency_df_standard['algorithm'] == algo]
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['efficiency'], 
                marker='o', linestyle='-', label=algo)
    
    # Set exact x-ticks
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.axhline(y=1.0, color='green', linestyle='--', alpha=0.7, label='Ideal Efficiency')
    
    plt.ylim(0, max(1.1, efficiency_df_standard['efficiency'].max() * 1.1))
    
    plt.title('Parallel Efficiency: MultiCore Implementations (Standard Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Efficiency (Speedup / Number of Cores)')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(EFFICIENCY_DIR, 'multicore_efficiency_standard.png'))
    plt.close()
    
    efficiency_data_large = []
    
    for size in large_sizes:
        seq_time = avg_data[(avg_data['language'] == 'C++') & 
                          (avg_data['algorithm'] == 'Line Multiplication (large sizes)') &
                          (avg_data['matrix_size'] == size)]['execution_time'].values
        
        if len(seq_time) > 0:
            seq_time = seq_time[0]
            
            # Calculate efficiency for each parallel algorithm
            for algo in parallel_algos_large:
                par_time = avg_data[(avg_data['language'] == 'C++') & 
                                  (avg_data['algorithm'] == algo) &
                                  (avg_data['matrix_size'] == size)]['execution_time'].values
                
                if len(par_time) > 0:
                    par_time = par_time[0]
                    speedup = seq_time / par_time
                    efficiency = speedup / NUM_CORES
                    
                    efficiency_data_large.append({
                        'matrix_size': size,
                        'algorithm': algo,
                        'efficiency': efficiency
                    })
    
    efficiency_df_large = pd.DataFrame(efficiency_data_large)
    
    plt.figure(figsize=(14, 10))
    
    for algo in parallel_algos_large:
        algo_data = efficiency_df_large[efficiency_df_large['algorithm'] == algo]
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['efficiency'], 
                marker='o', linestyle='-', label=algo.replace(' (large sizes)', ''))
    
    # Set exact x-ticks
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    # Draw line at ideal efficiency = 1
    plt.axhline(y=1.0, color='green', linestyle='--', alpha=0.7, label='Ideal Efficiency')
    
    plt.ylim(0, max(1.1, efficiency_df_large['efficiency'].max() * 1.1))
    
    plt.title('Parallel Efficiency: MultiCore Implementations (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Efficiency (Speedup / Number of Cores)')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(EFFICIENCY_DIR, 'multicore_efficiency_large.png'))
    plt.close()

# 5. Cache behavior comparison
def plot_cache_comparison():
    # L1 Cache - Standard sizes
    plt.figure(figsize=(14, 10))
    
    for algo in parallel_algos:
        algo_data = avg_data[(avg_data['language'] == 'C++') & 
                            (avg_data['algorithm'] == algo) &
                            (avg_data['matrix_size'].isin(standard_sizes))]
        
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['L1_DCM'], 
                marker='o', linestyle='-', label=f'{algo} - L1')
    
    # Set exact x-ticks
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('L1 Cache Misses: MultiCore Implementations (Standard Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L1 Cache Misses')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'multicore_L1_cache_standard.png'))
    plt.close()
    
    # L2 Cache - Standard sizes
    plt.figure(figsize=(14, 10))
    
    for algo in parallel_algos:
        algo_data = avg_data[(avg_data['language'] == 'C++') & 
                            (avg_data['algorithm'] == algo) &
                            (avg_data['matrix_size'].isin(standard_sizes))]
        
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['L2_DCM'], 
                marker='o', linestyle='-', label=f'{algo} - L2')
    
    # Set exact x-ticks
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('L2 Cache Misses: MultiCore Implementations (Standard Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L2 Cache Misses')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'multicore_L2_cache_standard.png'))
    plt.close()
    
    # Combined L1 and L2 - Standard sizes
    plt.figure(figsize=(14, 10))
    
    for algo in parallel_algos:
        algo_data = avg_data[(avg_data['language'] == 'C++') & 
                            (avg_data['algorithm'] == algo) &
                            (avg_data['matrix_size'].isin(standard_sizes))]
        
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['L1_DCM'], 
                marker='o', linestyle='-', label=f'{algo} - L1')
        plt.plot(algo_data['matrix_size'], algo_data['L2_DCM'], 
                marker='s', linestyle='--', label=f'{algo} - L2')
    
    # Set exact x-ticks
    plt.xticks(standard_sizes, [str(size) for size in standard_sizes])
    
    plt.title('Cache Misses: MultiCore Implementations (Standard Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Cache Misses')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'multicore_cache_combined_standard.png'))
    plt.close()
    
    # L1 Cache - Large sizes
    plt.figure(figsize=(14, 10))
    
    for algo in parallel_algos_large:
        algo_data = avg_data[(avg_data['language'] == 'C++') & 
                            (avg_data['algorithm'] == algo) &
                            (avg_data['matrix_size'].isin(large_sizes))]
        
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['L1_DCM'], 
                marker='o', linestyle='-', label=f'{algo.replace(" (large sizes)", "")} - L1')
    
    # Set exact x-ticks
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('L1 Cache Misses: MultiCore Implementations (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L1 Cache Misses')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'multicore_L1_cache_large.png'))
    plt.close()
    
    # L2 Cache - Large sizes
    plt.figure(figsize=(14, 10))
    
    for algo in parallel_algos_large:
        algo_data = avg_data[(avg_data['language'] == 'C++') & 
                            (avg_data['algorithm'] == algo) &
                            (avg_data['matrix_size'].isin(large_sizes))]
        
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['L2_DCM'], 
                marker='o', linestyle='-', label=f'{algo.replace(" (large sizes)", "")} - L2')
    
    # Set exact x-ticks
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('L2 Cache Misses: MultiCore Implementations (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('L2 Cache Misses')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'multicore_L2_cache_large.png'))
    plt.close()
    
    # Combined L1 and L2 - Large sizes
    plt.figure(figsize=(14, 10))
    
    for algo in parallel_algos_large:
        algo_data = avg_data[(avg_data['language'] == 'C++') & 
                            (avg_data['algorithm'] == algo) &
                            (avg_data['matrix_size'].isin(large_sizes))]
        
        algo_data = algo_data.sort_values('matrix_size')
        
        plt.plot(algo_data['matrix_size'], algo_data['L1_DCM'], 
                marker='o', linestyle='-', label=f'{algo.replace(" (large sizes)", "")} - L1')
        plt.plot(algo_data['matrix_size'], algo_data['L2_DCM'], 
                marker='s', linestyle='--', label=f'{algo.replace(" (large sizes)", "")} - L2')
    
    # Set exact x-ticks
    plt.xticks(large_sizes, [str(size) for size in large_sizes])
    
    plt.title('Cache Misses: MultiCore Implementations (Large Sizes)')
    plt.xlabel('Matrix Size')
    plt.ylabel('Cache Misses')
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(EXEC_TIME_DIR, 'multicore_cache_combined_large.png'))
    plt.close()

plot_execution_time_comparison()
plot_mflops_comparison()
plot_speedup_analysis()
plot_efficiency_analysis()
plot_cache_comparison()

print("Parallel analysis graphs have been generated successfully in the 'parallel' directory!")