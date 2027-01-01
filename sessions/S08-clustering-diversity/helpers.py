"""Two bits of plumbing for the S8 clustering exercise.

This is deliberately small. Loading the library, building fingerprints,
ranking by similarity and calling the clustering are all yours to write --
they are short, and thinking about what a cutoff *means* is most of the point
of the session.

What is here are the two things that go wrong silently:

  distance_matrix(fps)  -- gets the distances into the shape Butina wants
  grid_image(...)       -- draws molecules to a PNG

    from helpers import distance_matrix, grid_image
"""
from rdkit import DataStructs, RDLogger
from rdkit.Chem import Draw

RDLogger.DisableLog("rdApp.*")


def distance_matrix(fps):
    """Pairwise Tanimoto *distances*, in the flat form Butina expects.

    RDKit wants the lower triangle as one list, ordered (1,0), (2,0), (2,1),
    (3,0) and so on. Hand `ClusterData` a square matrix, or this list in the
    wrong order, and it will not raise -- it will cluster nonsense and tell you
    nothing about it. That is the one mistake in this exercise you cannot spot
    in the output, so it is done for you.

    Using it:

        from rdkit.ML.Cluster import Butina

        sim_cutoff = 0.6
        clusters = Butina.ClusterData(
            distance_matrix(fps), len(fps),
            1.0 - sim_cutoff,          # <- ClusterData wants a DISTANCE
            isDistData=True,
        )

    Note the `1.0 - sim_cutoff`. A cutoff of 0.6 in the task means "similar at
    0.6 or better"; ClusterData measures the other direction. Pass 0.6 straight
    in and it runs perfectly happily and answers a different question.

    One more thing worth knowing, since it will come up when you compare with
    your neighbour: the clustering depends on the *order* you pass the
    fingerprints in, not only on which ones they are. Butina repeatedly takes
    the compound with the most neighbours, and ties on that count are settled
    by position in the list.
    """
    fps = list(fps)
    dists = []
    for i in range(1, len(fps)):
        dists.extend(1.0 - s for s in DataStructs.BulkTanimotoSimilarity(fps[i], fps[:i]))
    return dists


def grid_image(mols, labels, path, per_row=4, size=(260, 260)):
    """Draw molecules to a PNG and return the path.

    `MolsToGridImage` returns different things depending on how it is called
    and where it is running, which makes copied snippets fail in confusing
    ways. This pins the arguments that matter and just writes a file.
    """
    img = Draw.MolsToGridImage(
        list(mols), molsPerRow=per_row, subImgSize=size,
        legends=[str(x) for x in labels], useSVG=False, returnPNG=False,
    )
    img.save(str(path))
    return path
