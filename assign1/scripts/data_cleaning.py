import pandas as pd

df = pd.read_csv("../data/final/data.csv")

# replacing empty block sizes with "None" to ensure proper grouping
df["block_size"] = df["block_size"].fillna("None")

# calculate mean execution time and cache misses
grouped = df.groupby(["language", "algorithm", "matrix_size", "block_size"], as_index=False)[["execution_time", "L1_DCM", "L2_DCM"]].mean()

# sort before grouping to ensure correct top 3 selection
df_sorted = df.sort_values(["language", "algorithm", "matrix_size", "block_size", "execution_time"])

# get top 3 for each unique group (needs to be a copy avoid a warning)
top3_per_group = df_sorted.groupby(["language", "algorithm", "matrix_size", "block_size"], as_index=False).head(3).copy()

# replacing "None" back to empty before saving
grouped["block_size"] = grouped["block_size"].replace("None", pd.NA)
top3_per_group["block_size"] = top3_per_group["block_size"].replace("None", pd.NA)

# order for the algorithms
algorithm_order = [
    "Multiplication",
    "Line Multiplication",
    "Line Multiplication (large sizes)",
    "Line Multiplication MultiCore Listing 1",
    "Line Multiplication MultiCore Listing 1 (large sizes)",
    "Line Multiplication MultiCore Listing 2",
    "Line Multiplication MultiCore Listing 2 (large sizes)",
    "Block Multiplication",
    "Block Multiplication (large sizes)"
]

# sorted mean grouped
grouped["algorithm"] = pd.Categorical(grouped["algorithm"], categories=algorithm_order, ordered=True)
grouped = grouped.sort_values(["language", "algorithm", "matrix_size", "block_size"])

# sort top 3 grouped
top3_per_group["algorithm"] = pd.Categorical(top3_per_group["algorithm"], categories=algorithm_order, ordered=True)
top3_per_group = top3_per_group.sort_values(["language", "algorithm", "matrix_size", "block_size"])


# Save results
grouped.to_csv("../data/final/average_time_and_cache_misses_aggregated_per_language_algorithm_matrix_size_and_block_size.csv", index=False)
top3_per_group.to_csv("../data/final/top_3_time_with_cache_misses_aggregated_per_language_algorithm_matrix_size_and_block_size.csv", index=False)
