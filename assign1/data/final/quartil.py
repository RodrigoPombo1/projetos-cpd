import pandas as pd
import os
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.ticker import FuncFormatter

top3_data = pd.read_csv('top_3_time_with_cache_misses_aggregated_per_language_algorithm_matrix_size_and_block_size.csv')
avg_data = pd.read_csv('average_time_and_cache_misses_aggregated_per_language_algorithm_matrix_size_and_block_size.csv')

if os.path.exists('data.csv'):
    data = pd.read_csv('data.csv')
    print(f"Loaded complete dataset with {len(data)} rows")
    has_complete_data = True
else:
    print("Complete dataset not found. Using only top 3 and average data.")
    has_complete_data = False

BOXPLOTS_DIR = 'boxplots'
if not os.path.exists(BOXPLOTS_DIR):
    os.makedirs(BOXPLOTS_DIR)

EXEC_TIME_DIR = os.path.join(BOXPLOTS_DIR, 'execution_time')
CACHE_DIR = os.path.join(BOXPLOTS_DIR, 'cache_misses')

for directory in [EXEC_TIME_DIR, CACHE_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)

plt.style.use('ggplot')
sns.set(style="whitegrid")

def format_time(x, pos):
    return f"{x:.2f}s"

def format_cache(x, pos):
    if x < 1e6:
        return f"{x/1e3:.1f}K"
    elif x < 1e9:
        return f"{x/1e6:.1f}M"
    else:
        return f"{x/1e9:.1f}B"

def create_execution_time_boxplot(language, algorithm, block_size=None):
    """Create a boxplot showing execution time distribution for a specific algorithm and language"""
    plt.figure(figsize=(12, 8))
    
    if block_size is not None:
        filtered_avg = avg_data[(avg_data['language'] == language) & 
                               (avg_data['algorithm'] == algorithm) &
                               (avg_data['block_size'] == block_size)]
        title = f"{language} - {algorithm} (Block Size: {int(block_size)}) - Execution Time Distribution"
        filename = f"{language.replace('+', 'p')}_{algorithm.replace(' ', '_')}_{int(block_size)}_time_boxplot"
    else:
        filtered_avg = avg_data[(avg_data['language'] == language) & 
                               (avg_data['algorithm'] == algorithm) &
                               (pd.isna(avg_data['block_size']))]
        title = f"{language} - {algorithm} - Execution Time Distribution"
        filename = f"{language.replace('+', 'p')}_{algorithm.replace(' ', '_')}_time_boxplot"
    
    filename = filename.replace('(', '').replace(')', '').replace(' ', '_')
    
    matrix_sizes = sorted(filtered_avg['matrix_size'].unique())
    
    boxplot_data = []
    boxplot_labels = []
    
    if has_complete_data:
        for matrix_size in matrix_sizes:
            if block_size is not None:
                filtered_data = data[(data['language'] == language) & 
                                    (data['algorithm'] == algorithm) & 
                                    (data['matrix_size'] == matrix_size) &
                                    (data['block_size'] == block_size)]
            else:
                filtered_data = data[(data['language'] == language) & 
                                    (data['algorithm'] == algorithm) & 
                                    (data['matrix_size'] == matrix_size) &
                                    (pd.isna(data['block_size']))]
                
            if len(filtered_data) >= 3:  
                boxplot_data.append(filtered_data['execution_time'].values)
                boxplot_labels.append(str(int(matrix_size)))
    else:
        for matrix_size in matrix_sizes:
            if block_size is not None:
                filtered_data = top3_data[(top3_data['language'] == language) & 
                                        (top3_data['algorithm'] == algorithm) & 
                                        (top3_data['matrix_size'] == matrix_size) &
                                        (top3_data['block_size'] == block_size)]
            else:
                filtered_data = top3_data[(top3_data['language'] == language) & 
                                        (top3_data['algorithm'] == algorithm) & 
                                        (top3_data['matrix_size'] == matrix_size) &
                                        (pd.isna(top3_data['block_size']))]
                
            if len(filtered_data) >= 3:  
                boxplot_data.append(filtered_data['execution_time'].values)
                boxplot_labels.append(str(int(matrix_size)))
    
    if boxplot_data:
        plt.boxplot(boxplot_data, labels=boxplot_labels, patch_artist=True)
        
        for i, matrix_size in enumerate(matrix_sizes):
            if i < len(boxplot_labels):  
                if block_size is not None:
                    avg_row = avg_data[(avg_data['language'] == language) & 
                                     (avg_data['algorithm'] == algorithm) & 
                                     (avg_data['matrix_size'] == matrix_size) &
                                     (avg_data['block_size'] == block_size)]
                else:
                    avg_row = avg_data[(avg_data['language'] == language) & 
                                     (avg_data['algorithm'] == algorithm) & 
                                     (avg_data['matrix_size'] == matrix_size) &
                                     (pd.isna(avg_data['block_size']))]
                
                if len(avg_row) > 0:
                    avg_time = avg_row['execution_time'].values[0]
                    plt.scatter(i+1, avg_time, color='red', marker='*', s=100, zorder=10, label='Average' if i == 0 else '')
        
        plt.title(title, fontsize=14)
        plt.xlabel('Matrix Size', fontsize=12)
        plt.ylabel('Execution Time (seconds)', fontsize=12)
        plt.grid(axis='y')
        
        plt.gca().yaxis.set_major_formatter(FuncFormatter(format_time))
        
        handles, labels = plt.gca().get_legend_handles_labels()
        if handles:
            plt.legend()
        
        plt.tight_layout()
        plt.savefig(os.path.join(EXEC_TIME_DIR, f"{filename}.png"), dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Created execution time boxplot for {language} - {algorithm}")
        return filename
    else:
        print(f"No sufficient data available for {title}")
        return None

def create_cache_miss_boxplot(algorithm, matrix_type, block_size=None):
    """Create a boxplot showing cache miss distribution for a specific algorithm and cache type (L1 or L2)"""
    language = "C++"
    
    plt.figure(figsize=(12, 8))
    
    if block_size is not None:
        filtered_avg = avg_data[(avg_data['language'] == language) & 
                               (avg_data['algorithm'] == algorithm) &
                               (avg_data['block_size'] == block_size)]
        title = f"{language} - {algorithm} (Block Size: {int(block_size)}) - {matrix_type} Cache Misses Distribution"
        filename = f"{language.replace('+', 'p')}_{algorithm.replace(' ', '_')}_{int(block_size)}_{matrix_type}_boxplot"
    else:
        filtered_avg = avg_data[(avg_data['language'] == language) & 
                               (avg_data['algorithm'] == algorithm) &
                               (pd.isna(avg_data['block_size']))]
        title = f"{language} - {algorithm} - {matrix_type} Cache Misses Distribution"
        filename = f"{language.replace('+', 'p')}_{algorithm.replace(' ', '_')}_{matrix_type}_boxplot"
    
    filename = filename.replace('(', '').replace(')', '').replace(' ', '_')
    
    matrix_sizes = sorted(filtered_avg['matrix_size'].unique())
    
    cache_column = f"{matrix_type}_DCM"
    
    boxplot_data = []
    boxplot_labels = []
    
    if has_complete_data:
        for matrix_size in matrix_sizes:
            if block_size is not None:
                filtered_data = data[(data['language'] == language) & 
                                    (data['algorithm'] == algorithm) & 
                                    (data['matrix_size'] == matrix_size) &
                                    (data['block_size'] == block_size)]
            else:
                filtered_data = data[(data['language'] == language) & 
                                    (data['algorithm'] == algorithm) & 
                                    (data['matrix_size'] == matrix_size) &
                                    (pd.isna(data['block_size']))]
                
            if len(filtered_data) >= 3: 
                boxplot_data.append(filtered_data[cache_column].values)
                boxplot_labels.append(str(int(matrix_size)))
    else:
        for matrix_size in matrix_sizes:
            if block_size is not None:
                filtered_data = top3_data[(top3_data['language'] == language) & 
                                        (top3_data['algorithm'] == algorithm) & 
                                        (top3_data['matrix_size'] == matrix_size) &
                                        (top3_data['block_size'] == block_size)]
            else:
                filtered_data = top3_data[(top3_data['language'] == language) & 
                                        (top3_data['algorithm'] == algorithm) & 
                                        (top3_data['matrix_size'] == matrix_size) &
                                        (pd.isna(top3_data['block_size']))]
                
            if len(filtered_data) >= 3: 
                boxplot_data.append(filtered_data[cache_column].values)
                boxplot_labels.append(str(int(matrix_size)))
    
    if boxplot_data:
        plt.boxplot(boxplot_data, labels=boxplot_labels, patch_artist=True)
        
        for i, matrix_size in enumerate(matrix_sizes):
            if i < len(boxplot_labels):  
                if block_size is not None:
                    avg_row = avg_data[(avg_data['language'] == language) & 
                                     (avg_data['algorithm'] == algorithm) & 
                                     (avg_data['matrix_size'] == matrix_size) &
                                     (avg_data['block_size'] == block_size)]
                else:
                    avg_row = avg_data[(avg_data['language'] == language) & 
                                     (avg_data['algorithm'] == algorithm) & 
                                     (avg_data['matrix_size'] == matrix_size) &
                                     (pd.isna(avg_data['block_size']))]
                
                if len(avg_row) > 0:
                    avg_cache = avg_row[cache_column].values[0]
                    plt.scatter(i+1, avg_cache, color='red', marker='*', s=100, zorder=10, label='Average' if i == 0 else '')
        
        plt.title(title, fontsize=14)
        plt.xlabel('Matrix Size', fontsize=12)
        plt.ylabel(f'{matrix_type} Cache Misses', fontsize=12)
        plt.grid(axis='y')
        
        plt.gca().yaxis.set_major_formatter(FuncFormatter(format_cache))
        
        handles, labels = plt.gca().get_legend_handles_labels()
        if handles:
            plt.legend()
        
        plt.tight_layout()
        plt.savefig(os.path.join(CACHE_DIR, f"{filename}.png"), dpi=300, bbox_inches='tight')
        plt.close()
        
        print(f"Created {matrix_type} cache miss boxplot for {language} - {algorithm}")
        return filename
    else:
        print(f"No sufficient data available for {title}")
        return None

def create_all_boxplots():
    """Create all boxplots for all algorithms and languages"""
    standard_algos = [
        'Multiplication', 
        'Line Multiplication', 
        'Line Multiplication MultiCore Listing 1',
        'Line Multiplication MultiCore Listing 2'
    ]
    
    for language in ['C++', 'Java']:
        for algo in standard_algos:
            if algo in avg_data[(avg_data['language'] == language)]['algorithm'].values:
                create_execution_time_boxplot(language, algo)
                
                if language == 'C++':
                    create_cache_miss_boxplot(algo, 'L1')
                    create_cache_miss_boxplot(algo, 'L2')
    
    block_algos = ['Block Multiplication']
    
    if 'Block Multiplication (large sizes)' in avg_data['algorithm'].values:
        block_algos.append('Block Multiplication (large sizes)')
    
    for language in ['C++', 'Java']:
        for algo in block_algos:
            if algo in avg_data[(avg_data['language'] == language)]['algorithm'].values:
                block_sizes = avg_data[(avg_data['language'] == language) & 
                                      (avg_data['algorithm'] == algo)]['block_size'].unique()
                
                for block_size in block_sizes:
                    if not pd.isna(block_size):
                        create_execution_time_boxplot(language, algo, block_size)
                        
                        if language == 'C++':
                            create_cache_miss_boxplot(algo, 'L1', block_size)
                            create_cache_miss_boxplot(algo, 'L2', block_size)

    print("All boxplot visualizations have been generated in the 'boxplots' directory.")

create_all_boxplots()