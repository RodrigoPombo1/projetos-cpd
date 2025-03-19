import pandas as pd

df = pd.read_csv("../data/final/data.csv")

grouped = df.groupby(["language", "algorithm", "matrix_size", "block_size"])[["execution_time", "L1_DCM", "L2_DCM"]].mean().reset_index()
top3_per_group = df.sort_values(["language", "algorithm", "matrix_size", "block_size", "execution_time"]) \
                        .groupby(["language", "algorithm", "matrix_size", "block_size"]) \
                        .head(3)

grouped.to_csv("../data/final/average_time_and_cache_misses_aggregated_per_language_algorithm_matrix_size_and_block_size.csv", index=False)
top3_per_group.to_csv("../data/final/top_3_time_with_cache_misses_aggregated_per_language_algorithm_matrix_size_and_block_size.csv", index=False)
