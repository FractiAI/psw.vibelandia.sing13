"""Neural X-Ray encodings for WP-NEURAL-XRAY-RHYME-2026-11-25.

XR-02 turns a residual trajectory into band-relative organization.
The raw residual is left to the current-tool baselines.
"""

from __future__ import annotations

import numpy as np

BANDS = [(0, 5), (6, 11), (12, 17), (18, 23), (24, 29), (30, 35)]


def cosine(a, b):
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    return float(np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-8))


def band_parent(resid, band):
    return resid[band[0] : band[1] + 1].mean(axis=0)


def encode(resid, bands=None):
    """XR-02. Layer departure from the band parent, plus band agreement."""
    bands = bands or BANDS
    feats = []
    parents = []
    for band in bands:
        parent = band_parent(resid, band)
        parents.append(parent)
        chunk = resid[band[0] : band[1] + 1]
        for layer in range(band[0], band[1] + 1):
            feats.append(1.0 - cosine(resid[layer], parent))
        if len(chunk) > 1:
            feats.append(float(np.mean([cosine(chunk[i], chunk[i + 1]) for i in range(len(chunk) - 1)])))
        else:
            feats.append(0.0)
    center = np.mean(parents, axis=0)
    for parent in parents:
        feats.append(cosine(parent, center))
    return np.asarray(feats, dtype=np.float64)


def detect(vectors):
    """XR-03. Lock the recurring discovery rhyme as the mean encoding."""
    return np.mean(np.stack(vectors), axis=0)


def match_score(vector, rhyme):
    """XR-04. Cosine of an encoding to a locked rhyme."""
    return cosine(vector, rhyme)


def reconstruct_hidden(resid, discovery_resids, hidden_layer, visible_layers):
    """XR-05. Rebuild a hidden layer from the locked band relation.

    The hidden band parent is carried from discovery, then shifted by the
    holdout-minus-discovery change on the visible layers. The discovery offset
    of the hidden layer from its band parent is added back.
    """
    disc = np.mean(np.stack(discovery_resids), axis=0)
    visible_shift = np.mean([resid[layer] - disc[layer] for layer in visible_layers], axis=0)
    band = next(item for item in BANDS if item[0] <= hidden_layer <= item[1])
    disc_parent = band_parent(disc, band)
    offset = disc[hidden_layer] - disc_parent
    return disc_parent + visible_shift + offset


def departure_profile(resid):
    profile = []
    for layer in range(len(resid)):
        band = next(item for item in BANDS if item[0] <= layer <= item[1])
        profile.append(1.0 - cosine(resid[layer], band_parent(resid, band)))
    return np.asarray(profile, dtype=np.float64)
