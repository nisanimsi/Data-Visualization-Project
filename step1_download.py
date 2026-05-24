import networkx as nx
import pandas as pd
import urllib.request
import gzip

# Download Bitcoin OTC Trust Network dataset
url = "https://snap.stanford.edu/data/soc-sign-bitcoinotc.csv.gz"
filename = "bitcoinotc.csv.gz"

print("Downloading dataset...")
urllib.request.urlretrieve(url, filename)

# Read and parse the CSV
with gzip.open(filename, 'rb') as f:
    df = pd.read_csv(f, header=None, names=['source', 'target', 'weight', 'time'])

print(f"Total edges: {len(df)}")
print(f"First 5 rows:")
print(df.head())

# Keep only positive trust relationships
df_positive = df[df['weight'] > 0]
print(f"\nPositive edges only: {len(df_positive)}")

# Save edge list
df_positive.to_csv("edge_list.csv", index=False)
print("edge_list.csv saved successfully!")