import pandas as pd
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.table import Table

avg_data = pd.read_csv('average_time_and_cache_misses_aggregated_per_language_algorithm_matrix_size_and_block_size.csv')
top3_data = pd.read_csv('top_3_time_with_cache_misses_aggregated_per_language_algorithm_matrix_size_and_block_size.csv')

TABLES_DIR = 'tables'
if not os.path.exists(TABLES_DIR):
    os.makedirs(TABLES_DIR)

def format_time(time_value):
    return f"{time_value:.4f}s"

def format_cache(cache_value):
    if cache_value is None or pd.isna(cache_value):
        return "N/A"
    elif cache_value < 1e6:
        return f"{cache_value/1e3:.2f}K"
    elif cache_value < 1e9:
        return f"{cache_value/1e6:.2f}M"
    else:
        return f"{cache_value/1e9:.2f}B"

def get_top3_runs(language, algorithm, matrix_size, block_size=None):
    """Get the top 3 runs for a specific configuration"""
    if block_size is not None:
        runs = top3_data[(top3_data['language'] == language) & 
                         (top3_data['algorithm'] == algorithm) & 
                         (top3_data['matrix_size'] == matrix_size) &
                         (top3_data['block_size'] == block_size)]
    else:
        runs = top3_data[(top3_data['language'] == language) & 
                         (top3_data['algorithm'] == algorithm) & 
                         (top3_data['matrix_size'] == matrix_size) &
                         (pd.isna(top3_data['block_size']))]
    
    runs = runs.sort_values('execution_time')
    return runs.head(3)

def create_table_image(data, headers, title, filename):
    """Create and save a table as an image"""
    row_height = 0.5
    col_width = 2.5
    
    fig_width = col_width * len(headers)
    fig_height = row_height * (len(data) + 1) + 1 
    
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    ax.axis('off')
    ax.axis('tight')
    
    table = ax.table(
        cellText=data,
        colLabels=headers,
        loc='center',
        cellLoc='center',
        colColours=['#f2f2f2'] * len(headers)
    )
    
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 1.5)  
    
    plt.title(title, fontsize=12, fontweight='bold', pad=20)
    
    plt.tight_layout()
    plt.savefig(os.path.join(TABLES_DIR, f"{filename}.png"), dpi=300, bbox_inches='tight')
    plt.close()

def create_execution_time_table(language, algorithm, block_size=None):
    """Create a table showing execution times for a specific algorithm and language"""
    if block_size is not None:
        filtered_avg = avg_data[(avg_data['language'] == language) & 
                               (avg_data['algorithm'] == algorithm) &
                               (avg_data['block_size'] == block_size)]
        title = f"{language} - {algorithm} (Block Size: {int(block_size)}) - Execution Time"
        filename = f"{language.replace('+', 'p')}_{algorithm.replace(' ', '_')}_{int(block_size)}_time"
    else:
        filtered_avg = avg_data[(avg_data['language'] == language) & 
                               (avg_data['algorithm'] == algorithm) &
                               (pd.isna(avg_data['block_size']))]
        title = f"{language} - {algorithm} - Execution Time"
        filename = f"{language.replace('+', 'p')}_{algorithm.replace(' ', '_')}_time"
    
    filename = filename.replace('(', '').replace(')', '').replace(' ', '_')
    
    filtered_avg = filtered_avg.sort_values('matrix_size')
    
    table_data = []
    headers = ["Matrix Size", "Fastest Run", "2nd Fastest Run", "3rd Fastest Run", "Average"]
    
    for _, row in filtered_avg.iterrows():
        matrix_size = int(row['matrix_size'])
        average_time = row['execution_time']
        
        top3_runs = get_top3_runs(language, algorithm, matrix_size, block_size)
        if len(top3_runs) >= 3:
            run_times = top3_runs['execution_time'].values[:3]
            table_row = [
                str(matrix_size),
                format_time(run_times[0]),
                format_time(run_times[1]),
                format_time(run_times[2]),
                format_time(average_time)
            ]
            table_data.append(table_row)
    
    create_table_image(table_data, headers, title, filename)
    
    return filename

def create_cache_miss_table(algorithm, matrix_type, block_size=None):
    """Create a table showing cache misses for a specific algorithm and cache type (L1 or L2)"""
    language = "C++"
    
    if block_size is not None:
        filtered_avg = avg_data[(avg_data['language'] == language) & 
                               (avg_data['algorithm'] == algorithm) &
                               (avg_data['block_size'] == block_size)]
        title = f"{language} - {algorithm} (Block Size: {int(block_size)}) - {matrix_type} Cache Misses"
        filename = f"{language.replace('+', 'p')}_{algorithm.replace(' ', '_')}_{int(block_size)}_{matrix_type}"
    else:
        filtered_avg = avg_data[(avg_data['language'] == language) & 
                               (avg_data['algorithm'] == algorithm) &
                               (pd.isna(avg_data['block_size']))]
        title = f"{language} - {algorithm} - {matrix_type} Cache Misses"
        filename = f"{language.replace('+', 'p')}_{algorithm.replace(' ', '_')}_{matrix_type}"
    
    filename = filename.replace('(', '').replace(')', '').replace(' ', '_')
    
    filtered_avg = filtered_avg.sort_values('matrix_size')
    
    table_data = []
    headers = ["Matrix Size", "Best Run", "2nd Best Run", "3rd Best Run", "Average"]
    
    cache_column = f"{matrix_type}_DCM"
    
    for _, row in filtered_avg.iterrows():
        matrix_size = int(row['matrix_size'])
        average_cache = row[cache_column]
        
        top3_runs = get_top3_runs(language, algorithm, matrix_size, block_size)
        if len(top3_runs) >= 3:
            cache_values = top3_runs[cache_column].values[:3]
            table_row = [
                str(matrix_size),
                format_cache(cache_values[0]),
                format_cache(cache_values[1]),
                format_cache(cache_values[2]),
                format_cache(average_cache)
            ]
            table_data.append(table_row)
    
    create_table_image(table_data, headers, title, filename)
    
    return filename

def create_all_tables():
    """Create all tables for all algorithms and languages"""
    standard_algos = [
        'Multiplication', 
        'Line Multiplication', 
        'Line Multiplication MultiCore Listing 1',
        'Line Multiplication MultiCore Listing 2'
    ]
    
    for language in ['C++', 'Java']:
        for algo in standard_algos:
            if algo in avg_data[(avg_data['language'] == language)]['algorithm'].values:
                print(f"Creating execution time table for {language} - {algo}")
                create_execution_time_table(language, algo)
                
                if language == 'C++':
                    print(f"Creating cache miss tables for {language} - {algo}")
                    create_cache_miss_table(algo, 'L1')
                    create_cache_miss_table(algo, 'L2')
    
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
                        print(f"Creating execution time table for {language} - {algo} - Block Size: {int(block_size)}")
                        create_execution_time_table(language, algo, block_size)
                        
                        if language == 'C++':
                            print(f"Creating cache miss tables for {language} - {algo} - Block Size: {int(block_size)}")
                            create_cache_miss_table(algo, 'L1', block_size)
                            create_cache_miss_table(algo, 'L2', block_size)

    print("All tables have been generated in the 'tables' directory.")

create_all_tables()