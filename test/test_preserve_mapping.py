import pandas as pd

def compare_mappings(file1_path, file2_path):
    # 1. Read the CSV files into DataFrames
    df1 = pd.read_csv(file1_path)
    df2 = pd.read_csv(file2_path)
    
    # Ensure the required columns exist
    required_cols = {'task', 'node', 'group'}
    if not required_cols.issubset(df1.columns) or not required_cols.issubset(df2.columns):
        raise ValueError(f"Both files must contain the following columns: {required_cols}")
        
    # 2. Merge the two DataFrames on the 'task' column
    # Suffixes are added to distinguish columns from file 1 and file 2
    merged_df = pd.merge(df1, df2, on='task', suffixes=('_file1', '_file2'))
    
    # 3. Test 1: Identify tasks assigned to DIFFERENT nodes
    diff_nodes = merged_df[merged_df['node_file1'] != merged_df['node_file2']]
    
    # 4. Test 2: Identify tasks assigned to DIFFERENT groups
    diff_groups = merged_df[merged_df['group_file1'] != merged_df['group_file2']]
    
    # --- Print the Results ---
    print(f"Comparing '{file1_path}' and '{file2_path}'\n")
    print("-" * 40)
    print("TEST 1: Tasks assigned to DIFFERENT NODES")
    print("-" * 40)
    if diff_nodes.empty:
        print("All matching tasks are assigned to the same node.\n")
    else:
        print(f"Found {len(diff_nodes)} differences:")
        print(diff_nodes[['task', 'node_file1', 'node_file2']].to_string(index=False))
        print("\n")
        
    print("-" * 40)
    print("TEST 2: Tasks assigned to DIFFERENT GROUPS")
    print("-" * 40)
    if diff_groups.empty:
        print("All matching tasks are assigned to the same group.\n")
    else:
        print(f"Found {len(diff_groups)} differences:")
        print(diff_groups[['task', 'node_file1', 'node_file2', 'group_file1', 'group_file2']].to_string(index=False))
        print("\n")
        
    # Return the DataFrames in case you want to save them or process them further
    return diff_nodes, diff_groups

# ==========================================
# Example usage:
# ==========================================
if __name__ == "__main__":
    # Replace these paths with your actual file paths
    file_path_1 = '../output/SDE/1774563495/same_arch/CONST/TIGHT/RELAXED_ILP/PreserveCore/STEP0/mapping.csv'
    file_path_2 = '../output/SDE/1774563495/same_arch/CONST/TIGHT/RELAXED_ILP/PreserveCore/STEP2/mapping.csv'  # Change this to the second file you want to compare
    
    # Run the comparison
    different_nodes_df, different_groups_df = compare_mappings(file_path_1, file_path_2)
    
    # Optional: If you want to save the differences to new CSV files
    # different_nodes_df.to_csv('different_nodes.csv', index=False)
    # different_groups_df.to_csv('different_groups.csv', index=False)