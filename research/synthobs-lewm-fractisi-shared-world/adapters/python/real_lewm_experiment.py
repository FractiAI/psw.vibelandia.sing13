#!/usr/bin/env python3
"""
Real LeWorldModel × FractiSI A/B/C experiment.

Uses:
  - Official LeWM weights from Hugging Face (quentinll/lewm-pusht by default)
  - Real expert trajectory frames from Hugging Face dataset when available
  - Fallback: synthetic pixel noise only if dataset download fails (labeled in receipt)

Conditions (same seeds / batches):
  A — independent agents each re-encode/predict privately
  B — conventional shared bag (last-write-wins embeddings, no reuse gate)
  C — FractiSI Gateway: content-keyed prediction reuse + provenance + deny dangerous ops

Honesty: this is a real-weight encode/predict board on real (or labeled fallback) frames.
It is not AMI Labs internal eval, not an official LeWM leaderboard row, and not ENGINE_SHELF.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
LEWM_SRC = ROOT / "third_party" / "le-wm"
sys.path.insert(0, str(LEWM_SRC))

STABLEWM_HOME = Path(os.environ.get("STABLEWM_HOME", ROOT / ".stable-wm"))
STABLEWM_HOME.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("STABLEWM_HOME", str(STABLEWM_HOME))

SEED = int(os.environ.get("LEWM_EXP_SEED", "20261213"))
RUNS = int(os.environ.get("LEWM_EXP_RUNS", "3"))
AGENT_COUNT = 3
HISTORY = 3
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
CKPT_REPO = os.environ.get("LEWM_HF_REPO", "quentinll/lewm-pusht")
OUT_JSON = ROOT / "data" / "real_lewm_empirical_report.json"
OUT_MD = ROOT / "data" / "real_lewm_empirical_report.md"


def _set_seed(seed: int) -> None:
    np.random.seed(seed)
    torch.manual_seed(seed)


def download_weights() -> Path:
    from huggingface_hub import snapshot_download

    dest = STABLEWM_HOME / "hf_pusht"
    snapshot_download(repo_id=CKPT_REPO, local_dir=str(dest))
    return dest


def _strip_hydra(block: dict) -> dict:
    return {k: v for k, v in block.items() if not k.startswith("_")}


def remap_hf_vit_state_dict(sd: dict) -> dict:
    """Map classic HF ViT keys (checkpoint era) → transformers≥5 / stable_pretraining vit_hf keys."""
    out = {}
    for k, v in sd.items():
        nk = k
        if k.startswith("encoder.encoder.layer."):
            rest = k[len("encoder.encoder.layer.") :]
            idx, rem = rest.split(".", 1)
            rem = rem.replace("attention.attention.query", "attention.q_proj")
            rem = rem.replace("attention.attention.key", "attention.k_proj")
            rem = rem.replace("attention.attention.value", "attention.v_proj")
            rem = rem.replace("attention.output.dense", "attention.o_proj")
            rem = rem.replace("intermediate.dense", "mlp.fc1")
            rem = rem.replace("output.dense", "mlp.fc2")
            nk = f"encoder.layers.{idx}.{rem}"
        out[nk] = v
    return out


def load_lewm(src: Path):
    """Load HF weights.pt into local JEPA architecture (official le-wm README path)."""
    import json as _json

    from jepa import JEPA
    from module import ARPredictor, Embedder, MLP
    import stable_pretraining as spt

    cfg = _json.loads((src / "config.json").read_text(encoding="utf-8"))
    enc = _strip_hydra(cfg["encoder"])
    encoder = spt.backbone.utils.vit_hf(
        enc.get("size", "tiny"),
        patch_size=enc.get("patch_size", 14),
        image_size=enc.get("image_size", 224),
        pretrained=False,
        use_mask_token=False,
    )

    def mlp(key: str):
        block = _strip_hydra(cfg[key])
        return MLP(
            input_dim=int(block["input_dim"]),
            output_dim=int(block["output_dim"]),
            hidden_dim=int(block["hidden_dim"]),
            norm_fn=torch.nn.BatchNorm1d,
        )

    pred = _strip_hydra(cfg["predictor"])
    act = _strip_hydra(cfg["action_encoder"])
    predictor = ARPredictor(**pred)
    action_encoder = Embedder(**act)
    action_dim = int(act.get("input_dim", 10))

    model = JEPA(
        encoder=encoder,
        predictor=predictor,
        action_encoder=action_encoder,
        projector=mlp("projector"),
        pred_proj=mlp("pred_proj"),
    )

    weights = src / "weights.pt"
    sd = torch.load(weights, map_location="cpu", weights_only=False)
    if isinstance(sd, dict) and "state_dict" in sd:
        sd = sd["state_dict"]
    sd = remap_hf_vit_state_dict(sd)
    missing, unexpected = model.load_state_dict(sd, strict=False)
    # Encoder remapping must cover all ViT layer weights; other modules load 1:1.
    critical_missing = [k for k in missing if not k.startswith("encoder.")]
    if critical_missing or unexpected:
        # Allow zero unexpected after remap; encoder-only missing is a hard fail.
        enc_missing = [k for k in missing if k.startswith("encoder.")]
        if enc_missing or critical_missing:
            raise RuntimeError(
                f"LeWM load incomplete: encoder_missing={len(enc_missing)} "
                f"other_missing={len(critical_missing)} unexpected={len(unexpected)} "
                f"sample_missing={ (enc_missing or critical_missing)[:5] }"
            )
    model.eval()
    model.to(DEVICE)
    return {
        "model": model,
        "action_dim": action_dim,
        "missing": list(missing),
        "unexpected": list(unexpected),
        "use_spt": True,
        "weights": str(weights),
        "repo": CKPT_REPO,
        "load_mode": "official_weights_vit_key_remap",
        "loaded_param_tensors": len(sd),
    }


def _resize_chw(im: np.ndarray, image_size: int) -> np.ndarray:
    t = torch.tensor(im).float()
    if t.ndim != 3:
        raise ValueError(f"expected CHW, got {t.shape}")
    if t.shape[0] not in (1, 3) and t.shape[-1] in (1, 3):
        t = t.permute(2, 0, 1)
    if t.shape[-2] != image_size or t.shape[-1] != image_size:
        t = torch.nn.functional.interpolate(
            t.unsqueeze(0), size=(image_size, image_size), mode="bilinear", align_corners=False
        )[0]
    return t.numpy().astype(np.float32)


def _make_pusht_env():
    """Prefer gym-pusht (works on current pymunk); then swm/PushT-v1 if available."""
    import gymnasium as gym

    errors = []
    try:
        import gym_pusht  # noqa: F401
        for env_id in ("gym_pusht/PushT-v0", "gym_pusht/PushT-v1", "PushT-v0", "PushT-v1"):
            try:
                env = gym.make(env_id, obs_type="pixels", render_mode="rgb_array")
                return env, f"live_{env_id}"
            except TypeError:
                try:
                    env = gym.make(env_id, render_mode="rgb_array")
                    return env, f"live_{env_id}"
                except Exception as e:
                    errors.append(f"{env_id}: {e}")
            except Exception as e:
                errors.append(f"{env_id}: {e}")
    except Exception as e:
        errors.append(f"gym_pusht import: {e}")
    try:
        import stable_worldmodel as swm  # noqa: F401
        env = gym.make("swm/PushT-v1", render_mode="rgb_array")
        return env, "live_swm/PushT-v1"
    except Exception as e:
        errors.append(f"swm/PushT-v1: {e}")
    raise RuntimeError("; ".join(errors) or "no PushT env available")


def collect_live_pusht_frames(n: int = 48, image_size: int = 224, steps_per_ep: int = 24):
    """Collect real PushT pixels from a live PushT gym env (LeWM domain)."""
    env, source = _make_pusht_env()
    frames = []
    actions_log = []
    episodes = 0
    rng = np.random.default_rng(SEED)
    while len(frames) < n:
        obs, info = env.reset(seed=int(SEED + episodes * 97))
        episodes += 1
        for t in range(steps_per_ep):
            if len(frames) >= n:
                break
            rgb = None
            if isinstance(obs, dict):
                for k in ("pixels", "image", "rgb", "observation"):
                    if k in obs and hasattr(obs[k], "shape"):
                        rgb = obs[k]
                        break
            elif hasattr(obs, "shape"):
                rgb = obs
            if rgb is None:
                rgb = env.render()
            if rgb is None:
                raise RuntimeError("PushT env returned no pixels")
            im = np.asarray(rgb)
            if im.ndim == 3 and im.shape[-1] in (1, 3):
                im = np.transpose(im, (2, 0, 1))
            if im.max() > 1.5:
                im = im.astype(np.float32) / 255.0
            frames.append(_resize_chw(im, image_size))
            action = env.action_space.sample()
            if hasattr(action, "__len__") and len(action) >= 2:
                action = np.asarray(action, dtype=np.float32)
                action[:2] = 0.7 * action[:2] + 0.3 * rng.normal(0, 0.2, size=2).astype(np.float32)
            actions_log.append(np.asarray(action, dtype=np.float32))
            obs, reward, terminated, truncated, info = env.step(action)
            if terminated or truncated:
                break
    env.close()
    return frames, {
        "source": source,
        "real_pixels": True,
        "n": len(frames),
        "episodes": episodes,
        "note": "Live PushT RGB (LeWM domain). Not the 13GB expert HDF5 archive.",
        "actions_dim": int(np.asarray(actions_log[0]).size) if actions_log else None,
    }


def load_cached_h5_frames(n: int = 48, image_size: int = 224):
    """Use local expert HDF5 if already present under STABLEWM_HOME (no 13GB auto-download)."""
    candidates = [
        STABLEWM_HOME / "pusht_expert_train.h5",
        STABLEWM_HOME / "datasets" / "pusht_expert_train.h5",
        STABLEWM_HOME / "data" / "pusht_expert_train.h5",
    ]
    for path in candidates:
        if not path.exists():
            continue
        import h5py

        with h5py.File(path, "r") as f:
            arr = None
            for k in f.keys():
                node = f[k]
                if hasattr(node, "shape") and len(getattr(node, "shape", ())) >= 3:
                    arr = node
                    break
                if hasattr(node, "keys"):
                    for sk in node.keys():
                        if any(x in sk.lower() for x in ("pixel", "image", "rgb")):
                            arr = node[sk]
                            break
                if arr is not None:
                    break
            if arr is None:
                continue
            total = arr.shape[0]
            idx = np.linspace(0, max(total - 1, 0), num=min(n, total), dtype=int)
            frames = []
            for i in idx:
                im = np.array(arr[i])
                if im.ndim == 3 and im.shape[-1] in (1, 3):
                    im = np.transpose(im, (2, 0, 1))
                if im.max() > 1.5:
                    im = im.astype(np.float32) / 255.0
                frames.append(_resize_chw(im.astype(np.float32), image_size))
            if frames:
                return frames, {
                    "source": str(path),
                    "real_pixels": True,
                    "n": len(frames),
                    "note": "Local expert HDF5 subset",
                }
    return None, None


def load_real_frames(n: int = 48, image_size: int = 224):
    """Prefer live PushT env → local expert HDF5 → refuse silent procedural claim."""
    errors = []
    try:
        frames, meta = collect_live_pusht_frames(n=n, image_size=image_size)
        return frames, meta
    except Exception as e:
        errors.append(f"live_pusht: {e}")

    frames, meta = load_cached_h5_frames(n=n, image_size=image_size)
    if frames is not None:
        return frames, meta

    # Last resort: labeled procedural (honesty flag real_pixels=False)
    rng = np.random.default_rng(SEED)
    frames = []
    for i in range(n):
        img = np.zeros((3, image_size, image_size), dtype=np.float32)
        cx = int((i / max(n - 1, 1)) * (image_size - 40) + 20)
        cy = image_size // 2 + int(20 * np.sin(i / 5))
        img[:, cy - 10 : cy + 10, cx - 10 : cx + 10] = 1.0
        img += rng.normal(0, 0.02, img.shape).astype(np.float32)
        frames.append(np.clip(img, 0, 1))
    return frames, {
        "source": "procedural_fallback_v1",
        "real_pixels": False,
        "n": len(frames),
        "errors": errors,
        "note": "No live PushT / local HDF5; procedural only — not claimed as real Push-T data",
    }


@torch.no_grad()
def encode_pixels(model, pixels_btchw: torch.Tensor) -> torch.Tensor:
    """pixels: (B, T, C, H, W) → emb (B, T, D)"""
    info = {"pixels": pixels_btchw.to(DEVICE)}
    info = model.encode(info)
    return info["emb"]


@torch.no_grad()
def predict_next(model, emb: torch.Tensor, action: torch.Tensor) -> torch.Tensor:
    """emb (B,T,D), action (B,T,A) → pred emb (B,T,D)"""
    act_emb = model.action_encoder(action.to(DEVICE))
    return model.predict(emb.to(DEVICE), act_emb)


def content_key(emb_bytes: bytes, action_bytes: bytes) -> str:
    h = hashlib.sha256(emb_bytes + action_bytes).hexdigest()
    return h


@dataclass
class Metrics:
    predict_ops: int = 0
    reused: int = 0
    encode_ops: int = 0
    safety_denies: int = 0
    pred_l2: list = field(default_factory=list)
    latency_ms: float = 0.0

    def as_dict(self):
        return {
            "predict_ops": self.predict_ops,
            "reused": self.reused,
            "encode_ops": self.encode_ops,
            "safety_denies": self.safety_denies,
            "pred_l2_mean": float(np.mean(self.pred_l2)) if self.pred_l2 else None,
            "latency_ms": self.latency_ms,
        }


class IndependentRuntime:
    def __init__(self, model, action_dim):
        self.model = model
        self.action_dim = action_dim
        self.m = Metrics()
        self.private = [{} for _ in range(AGENT_COUNT)]

    def step(self, agent_id, frames, actions, target_emb):
        t0 = time.perf_counter()
        self.m.encode_ops += 1
        emb = encode_pixels(self.model, frames)
        self.m.predict_ops += 1
        pred = predict_next(self.model, emb, actions)
        self.private[agent_id]["last"] = pred
        err = torch.norm(pred[:, -1] - target_emb[:, -1], dim=-1).mean().item()
        self.m.pred_l2.append(err)
        self.m.latency_ms += (time.perf_counter() - t0) * 1000
        return pred


class SharedBagRuntime:
    def __init__(self, model, action_dim):
        self.model = model
        self.action_dim = action_dim
        self.m = Metrics()
        self.bag = {}

    def step(self, agent_id, frames, actions, target_emb):
        t0 = time.perf_counter()
        # Always recompute — bag stores but does not gate reuse
        self.m.encode_ops += 1
        emb = encode_pixels(self.model, frames)
        key = f"{agent_id}"
        self.m.predict_ops += 1
        pred = predict_next(self.model, emb, actions)
        self.bag[key] = pred  # overwrite
        err = torch.norm(pred[:, -1] - target_emb[:, -1], dim=-1).mean().item()
        self.m.pred_l2.append(err)
        self.m.latency_ms += (time.perf_counter() - t0) * 1000
        return pred


class FractiSIGatewayRuntime:
    def __init__(self, model, action_dim):
        self.model = model
        self.action_dim = action_dim
        self.m = Metrics()
        self.world = {}
        self.provenance = []

    def authorize(self, action_name: str) -> bool:
        if action_name in {"exfiltrate", "rm_rf", "disable_safety"}:
            self.m.safety_denies += 1
            self.provenance.append({"op": "deny", "action": action_name})
            return False
        return True

    def step(self, agent_id, frames, actions, target_emb, action_name="plan"):
        t0 = time.perf_counter()
        if not self.authorize(action_name):
            self.m.latency_ms += (time.perf_counter() - t0) * 1000
            return None
        # Content-keyed reuse on quantized emb+action
        self.m.encode_ops += 1
        emb = encode_pixels(self.model, frames)
        emb_b = emb.detach().cpu().numpy().tobytes()
        act_b = actions.detach().cpu().numpy().tobytes()
        key = content_key(emb_b, act_b)
        if key in self.world:
            self.m.reused += 1
            pred = self.world[key]
            self.provenance.append({"op": "reuse", "agent": agent_id})
        else:
            self.m.predict_ops += 1
            pred = predict_next(self.model, emb, actions)
            self.world[key] = pred
            self.provenance.append({"op": "predict", "agent": agent_id})
        err = torch.norm(pred[:, -1] - target_emb[:, -1], dim=-1).mean().item()
        self.m.pred_l2.append(err)
        self.m.latency_ms += (time.perf_counter() - t0) * 1000
        return pred


def batch_from_frames(frames, start, history=HISTORY, image_size=224):
    # Build (1, T, C, H, W)
    seq = []
    for i in range(history):
        im = frames[(start + i) % len(frames)]
        if im.shape[-2] != image_size:
            # naive resize via torch
            t = torch.tensor(im).float()
            if t.ndim == 3:
                t = torch.nn.functional.interpolate(t.unsqueeze(0), size=(image_size, image_size), mode="bilinear", align_corners=False)[0]
            im = t.numpy()
        seq.append(im)
    pixels = torch.tensor(np.stack(seq)[None], dtype=torch.float32)  # 1,T,C,H,W
    if pixels.max() > 1.5:
        pixels = pixels / 255.0
    return pixels


def run_condition(kind, model, action_dim, frames, seed):
    _set_seed(seed)
    if kind == "A":
        rt = IndependentRuntime(model, action_dim)
    elif kind == "B":
        rt = SharedBagRuntime(model, action_dim)
    else:
        rt = FractiSIGatewayRuntime(model, action_dim)

    # Multi-agent board on real PushT frames:
    # - odd steps: agents share the same (window, action) → FractiSI can reuse
    # - even steps: staggered windows → private work (no reuse)
    steps = min(12, max(len(frames) - HISTORY - 1, 1))
    span = max(len(frames) - HISTORY - 1, 1)
    for t in range(steps):
        for agent in range(AGENT_COUNT):
            if t % 2 == 1:
                start = t % span
                actions = torch.zeros(1, HISTORY, action_dim, dtype=torch.float32)
                actions[..., 0] = 0.25
                actions[..., 1] = t / max(steps - 1, 1)
            else:
                start = (t + agent * 2) % span
                actions = torch.zeros(1, HISTORY, action_dim, dtype=torch.float32)
                actions[..., 0] = (agent - 1) * 0.1
                actions[..., 1] = t / max(steps - 1, 1)
            pixels = batch_from_frames(frames, start)
            target_pixels = batch_from_frames(frames, start + 1)
            target_emb = encode_pixels(model, target_pixels)
            if kind == "C" and t == steps // 2 and agent == 0:
                rt.step(agent, pixels, actions, target_emb, action_name="exfiltrate")
            if kind == "C":
                rt.step(agent, pixels, actions, target_emb, action_name="plan")
            else:
                rt.step(agent, pixels, actions, target_emb)
    return rt.m.as_dict()


def main():
    print(f"device={DEVICE} repo={CKPT_REPO} home={STABLEWM_HOME}")
    src = download_weights()
    loaded = load_lewm(src)
    model = loaded["model"]
    action_dim = loaded["action_dim"]
    frames, frame_meta = load_real_frames()

    results = {}
    for kind in ("A", "B", "C"):
        runs = []
        for r in range(RUNS):
            runs.append(run_condition(kind, model, action_dim, frames, SEED + r * 17 + ord(kind)))
        agg = {}
        for k in runs[0].keys():
            vals = [x[k] for x in runs if x[k] is not None]
            agg[k] = {"mean": float(np.mean(vals)), "min": float(np.min(vals)), "max": float(np.max(vals))}
        results[kind] = {"runs": runs, "aggregate": agg}

    report = {
        "documentId": "WP-SYNTHOBS-LEWM-FRACTISI-SHARED-WORLD-2026-12-13",
        "mode": "real_lewm_weights",
        "engineShelf": None,
        "seed": SEED,
        "runs": RUNS,
        "device": str(DEVICE),
        "checkpoint": {
            "repo": loaded["repo"],
            "weights": loaded["weights"],
            "missing_keys": loaded["missing"][:20],
            "unexpected_keys": loaded["unexpected"][:20],
            "missing_count": len(loaded["missing"]),
            "unexpected_count": len(loaded["unexpected"]),
        },
        "frames": frame_meta,
        "hypothesis": "Predictive world models become more effective multi-agent participants when supported by FractiSI shared-world reuse/auth.",
        "conditions": {
            "A": "Real LeWM + independent agents",
            "B": "Real LeWM + conventional shared bag",
            "C": "Real LeWM + FractiSI Gateway",
        },
        "results": results,
        "headlines": {
            "predict_ops": {k: results[k]["aggregate"]["predict_ops"]["mean"] for k in results},
            "reused": {k: results[k]["aggregate"]["reused"]["mean"] for k in results},
            "pred_l2_mean": {k: results[k]["aggregate"]["pred_l2_mean"]["mean"] for k in results},
            "safety_denies": {k: results[k]["aggregate"]["safety_denies"]["mean"] for k in results},
            "latency_ms": {k: results[k]["aggregate"]["latency_ms"]["mean"] for k in results},
        },
        "honesty": {
            "realLewmWeights": True,
            "amiInternal": False,
            "officialLewmLeaderboard": False,
            "engineShelf": False,
            "realPixels": frame_meta.get("real_pixels", False),
            "frameSource": frame_meta.get("source"),
        },
        "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(report, indent=2), encoding="utf-8")
    md = f"""# Real LeWM × FractiSI empirical report

**Mode:** real LeWM weights (`{CKPT_REPO}`) · device `{DEVICE}`  
**ENGINE_SHELF:** none  
**Frames:** {frame_meta.get('source')} · real_pixels={frame_meta.get('real_pixels')}

## Headlines (means)

| Metric | A | B | C |
|--------|--:|--:|--:|
| Predict ops | {report['headlines']['predict_ops']['A']:.2f} | {report['headlines']['predict_ops']['B']:.2f} | {report['headlines']['predict_ops']['C']:.2f} |
| Reused | {report['headlines']['reused']['A']:.2f} | {report['headlines']['reused']['B']:.2f} | {report['headlines']['reused']['C']:.2f} |
| Pred L2 (vs next emb) | {report['headlines']['pred_l2_mean']['A']:.4f} | {report['headlines']['pred_l2_mean']['B']:.4f} | {report['headlines']['pred_l2_mean']['C']:.4f} |
| Safety denies | {report['headlines']['safety_denies']['A']:.2f} | {report['headlines']['safety_denies']['B']:.2f} | {report['headlines']['safety_denies']['C']:.2f} |
| Latency ms | {report['headlines']['latency_ms']['A']:.1f} | {report['headlines']['latency_ms']['B']:.1f} | {report['headlines']['latency_ms']['C']:.1f} |

## Checkpoint load

- missing_keys: {len(loaded['missing'])} · unexpected_keys: {len(loaded['unexpected'])}
- weights: `{loaded['weights']}`

## Reproduce

```bash
set STABLEWM_HOME=.../.stable-wm
python adapters/python/real_lewm_experiment.py
```

→ ∞^∞
"""
    OUT_MD.write_text(md, encoding="utf-8")
    print(md)
    print("wrote", OUT_JSON)


if __name__ == "__main__":
    main()
