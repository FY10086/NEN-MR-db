"""Score the same cells in PCA and Harmony using scib-metrics 0.6.1."""
import json
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from anndata import AnnData
from scipy import sparse
from scib_metrics.benchmark import Benchmarker
from scib_metrics.nearest_neighbors import NeighborsResults
from sklearn.neighbors import NearestNeighbors

# 01 Read the paired input ----
root = Path("work/scib")
df = pd.read_csv(root / "paired_input.tsv.gz", sep="\t").set_index("cell_id", verify_integrity=True)
cohort = pd.read_csv("01_data_inclusion_and_preparation/cohort.tsv", sep="\t", dtype=str)
groups = cohort.set_index("sample.ID", verify_integrity=True)["type"]
df["tissue_origin"] = df["batch"].map(groups)
assert df["tissue_origin"].isin(["Normal", "NEN"]).all()
expected = set(groups.index)
if len(expected) != 76 or groups.index.hasnans:
    raise ValueError("Expected 76 distinct sample IDs in cohort.tsv")


def check_coverage(batches):
    observed = set(batches)
    if observed != expected:
        raise ValueError(f"Expected all 76 samples. Missing: {expected - observed}, unexpected: {observed - expected}")


check_coverage(df["batch"])
assert not df[["batch", "celltype"]].isna().any().any()

# 02 Draw the same cells for both embeddings ----
n = 12000
sizes = df.groupby("batch", sort=True).size()
targets = n * sizes / sizes.sum()
allocation = np.floor(targets).astype(int).clip(lower=1)
remaining = n - allocation.sum()
order = (targets - allocation).sort_values(ascending=False, kind="stable")
allocation.loc[order.index[:remaining]] += 1
rng = np.random.default_rng(42)
indices = np.concatenate([
    rng.choice(rows, size=allocation[key], replace=False)
    for key, rows in df.groupby("batch", sort=True).indices.items()
])
draw = df.iloc[np.sort(indices)].copy()
assert len(draw) == n
check_coverage(draw["batch"])
assert set(draw.celltype) == set(df.celltype)

columns = ["dataset", "sample_id", "organ", "tissue_origin", "lineage", "celltype", "batch"]
draw[columns].to_csv(root / "official_draw.tsv.gz", sep="\t")
draw.groupby(["organ", "celltype"], observed=True).size().to_csv(
    root / "draw_by_organ_celltype.tsv", sep="\t"
)

# 03 Align PCA and Harmony coordinates ----
adata = AnnData(sparse.csr_matrix((len(draw), 0)), obs=draw[["batch", "celltype"]].copy())
for key in ("PCA", "Harmony"):
    cols = [f"{key.lower()}_{j}" for j in range(1, 31)]
    adata.obsm[key] = draw[cols].to_numpy(dtype=np.float32, copy=True)
    assert np.isfinite(adata.obsm[key]).all()

# 04 Supply the exact-neighbor callback required by scIB ----
def exact(x, k):
    model = NearestNeighbors(n_neighbors=k, algorithm="brute", metric="euclidean", n_jobs=1)
    distances, indices = model.fit(x).kneighbors(x)
    return NeighborsResults(indices=indices, distances=distances)

benchmark = Benchmarker(
    adata, batch_key="batch", label_key="celltype",
    embedding_obsm_keys=["PCA", "Harmony"],
    pre_integrated_embedding_obsm_key="PCA", n_jobs=4, progress_bar=True,
)
benchmark.prepare(neighbor_computer=exact)
benchmark.benchmark()

# 05 Save unscaled scores and settings ----
scores = benchmark.get_results(min_max_scale=False)
assert np.isfinite(scores.loc[["PCA", "Harmony"]].astype(float).to_numpy()).all()
scores.to_csv(root / "official_scores.tsv", sep="\t")
settings = dict(
    paired_samples=df.batch.nunique(), evaluated_samples=draw.batch.nunique(),
    paired_cells=len(df), official_evaluated_cells=len(draw), batch="dataset + sample_id",
    label="final celltype", dims=30, draw_seed=42, min_max_scale=False,
    neighbor_method="exact Euclidean including self",
    sampling="proportional by sample with a minimum of one and largest remainders",
    version={k: version(k) for k in ["scib-metrics", "jax", "anndata", "numpy", "scikit-learn"]},
)
(root / "official_settings.json").write_text(json.dumps(settings, indent=2))
