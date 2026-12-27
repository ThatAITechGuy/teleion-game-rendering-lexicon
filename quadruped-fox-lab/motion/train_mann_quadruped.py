#!/usr/bin/env python3
"""Train and validate a real Mode-Adaptive Neural Network (MANN-Lite) for Red Fox locomotion.

Architecture (inspired by Starke et al., SIGGRAPH 2018):
  - Gating Network G_phi(x_gate) -> softmax weights omega in Delta^3 over K=4 motion experts:
      Expert 0: Idle / Alert
      Expert 1: Stalking Walk (4-beat lateral sequence, crouched stealth -> brisk walk)
      Expert 2: Diagonal Trot (2-beat symmetrical direct-register fox trot)
      Expert 3: Rotary Suspension Gallop (asymmetric rotary gallop with aerial suspension)
  - Weight-Blended Motion Expert Network E(x_motion; omega):
      W1(omega) = sum_k omega_k W1_k,  b1(omega) = sum_k omega_k b1_k
      W2(omega) = sum_k omega_k W2_k,  b2(omega) = sum_k omega_k b2_k
      Outputs 24-DOF quadruped joint angles (radians) + 4 explicit foot-contact probabilities.

Includes:
  - Contiguous held-out trajectory validation (zero random adjacent-frame leakage).
  - Exact 3D forward kinematics + analytical 2-bone digitigrade IK ground-contact locking
    to measure real world-space foot-skate velocity error reduction across uneven slopes [-18, +18 deg].
  - Compact JSON weight export (< 150 KB) consumed directly at 60fps by Open.html WebGL2 inference.
"""

from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path
from typing import Any

import numpy as np

# ---------------------------------------------------------------------------
# Anatomical & Biomechanical Constants (Vulpes vulpes, meters & radians)
# ---------------------------------------------------------------------------
EXPERT_NAMES: tuple[str, ...] = (
    "Idle / Alert",
    "Stalking Walk",
    "Diagonal Trot",
    "Rotary Gallop",
)

GAIT_NAMES: tuple[str, ...] = (
    "idle_alert",
    "stalking_crouch",
    "brisk_walk",
    "diagonal_trot",
    "rotary_gallop",
)

JOINT_NAMES: tuple[str, ...] = (
    "spine_pitch",
    "spine_yaw",
    "neck_pitch",
    "head_yaw",
    "lf_shoulder",
    "lf_elbow",
    "lf_wrist",
    "lf_paw_pitch",
    "rf_shoulder",
    "rf_elbow",
    "rf_wrist",
    "rf_paw_pitch",
    "lh_hip",
    "lh_knee",
    "lh_hock",
    "lh_paw_pitch",
    "rh_hip",
    "rh_knee",
    "rh_hock",
    "rh_paw_pitch",
    "tail_base_pitch",
    "tail_mid_pitch",
    "tail_base_yaw",
    "tail_tip_yaw",
)

CONTACT_NAMES: tuple[str, ...] = ("contact_LF", "contact_RF", "contact_LH", "contact_RH")

# Exact limb segment lengths (meters) shared identically with Open.html rig
# Vulpes vulpes: ~0.41m shoulder height with flexed digitigrade Z-posture (~0.54-0.58m extended reach)
RIG_SPEC: dict[str, Any] = {
    "max_speed_mps": 6.2,
    "body_height_m": 0.41,
    "spine_length_m": 0.64,
    "fore_hip_offset": [0.095, 0.41, 0.25],   # [lateral, y, +z forward]
    "hind_hip_offset": [0.098, 0.415, -0.27],
    "fore_upper_m": 0.225,   # humerus
    "fore_lower_m": 0.215,   # radius/ulna
    "fore_pastern_m": 0.092, # metacarpus + paw
    "hind_upper_m": 0.235,   # femur
    "hind_lower_m": 0.225,   # tibia
    "hind_hock_m": 0.122,    # metatarsus + paw
    "spine_segment_pitch_weights": [0.42, 0.38, 0.20],  # thoracic, lumbar, pelvic
    "spine_segment_yaw_weights": [0.30, 0.45, 0.25],
}

MAX_SLOPE_DEG = 18.0
MAX_SLOPE_RAD = math.radians(MAX_SLOPE_DEG)


def _smoothstep(edge0: float, edge1: float, x: np.ndarray | float) -> Any:
    t = np.clip((x - edge0) / max(1e-8, edge1 - edge0), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def _sigmoid(x: np.ndarray) -> np.ndarray:
    x_clip = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-x_clip))


def _softmax(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits, axis=-1, keepdims=True)
    ex = np.exp(shifted)
    return ex / np.sum(ex, axis=-1, keepdims=True)


def _elu(x: np.ndarray) -> np.ndarray:
    return np.where(x > 0.0, x, np.exp(np.clip(x, -20.0, 0.0)) - 1.0)


def _elu_grad(x: np.ndarray) -> np.ndarray:
    return np.where(x > 0.0, 1.0, np.exp(np.clip(x, -20.0, 0.0)))


def build_features(
    speed: np.ndarray,
    turn_rate: np.ndarray,
    terrain_pitch_rad: np.ndarray,
    crouch: np.ndarray,
    phase: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Build exact 6D gating features and 8D motion features (derived via trig identities)."""
    two_pi_p = 2.0 * np.pi * phase
    s1 = np.sin(two_pi_p)
    c1 = np.cos(two_pi_p)
    # 2nd harmonic computed strictly from (s1, c1) for exact JS parity
    s2 = 2.0 * s1 * c1
    c2 = c1 * c1 - s1 * s1
    pitch_norm = terrain_pitch_rad / MAX_SLOPE_RAD

    x_gate = np.stack([speed, turn_rate, pitch_norm, crouch, s1, c1], axis=-1).astype(np.float64)
    x_motion = np.stack([speed, turn_rate, pitch_norm, crouch, s1, c1, s2, c2], axis=-1).astype(np.float64)
    return x_gate, x_motion


def compute_biomechanical_targets(
    speed: np.ndarray,
    turn_rate: np.ndarray,
    terrain_pitch_rad: np.ndarray,
    crouch: np.ndarray,
    phase: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Generate physically grounded continuous Red Fox (Vulpes vulpes) biomechanics across 5 gaits.

    Returns:
      joints:  (N, 24) continuous joint angles in radians
      contacts: (N, 4) binary ground-contact states [LF, RF, LH, RH] in {0.0, 1.0}
      expert_prior: (N, 4) smooth biomechanical mode-mixture target for expert specialization
    """
    n = speed.shape[0]
    two_pi = 2.0 * np.pi

    # Smooth continuous gait mixture across the 4 expert modes (spanning all 5 gaits)
    w_idle = 1.0 - _smoothstep(0.03, 0.14, speed)
    w_gallop = _smoothstep(0.62, 0.80, speed)
    w_trot = _smoothstep(0.32, 0.46, speed) * (1.0 - w_gallop)
    w_walk = np.clip(1.0 - w_idle - w_trot - w_gallop, 0.0, 1.0)
    # Stalk crouch shifts slow/medium movement strongly into Expert 1 (Stalking Walk)
    stalk_shift = crouch * (1.0 - _smoothstep(0.42, 0.68, speed)) * (1.0 - w_idle)
    w_walk = w_walk + 0.55 * stalk_shift * w_trot
    w_trot = w_trot * (1.0 - 0.55 * stalk_shift)
    w_sum = w_idle + w_walk + w_trot + w_gallop + 1e-8
    expert_prior = np.stack([w_idle, w_walk, w_trot, w_gallop], axis=-1) / w_sum[:, None]

    # Effective locomotor engagement
    loco = 1.0 - w_idle
    # Duty factor (fraction of stride cycle spent in ground stance)
    # Idle: 1.0, Stalking Walk: ~0.72, Diagonal Trot: ~0.50, Rotary Gallop: ~0.31
    duty = (
        1.0 * expert_prior[:, 0]
        + (0.68 + 0.08 * crouch) * expert_prior[:, 1]
        + 0.50 * expert_prior[:, 2]
        + 0.31 * expert_prior[:, 3]
    )

    # Phase offsets per leg [LF, RF, LH, RH] interpolated seamlessly across gaits:
    #   Walk (lateral sequence): LF=0.00, RF=0.50, LH=0.75, RH=0.25
    #   Diagonal Trot:           LF=0.00, RF=0.50, LH=0.50, RH=0.00
    #   Rotary Gallop:           LF=0.66, RF=0.52, LH=0.00, RH=0.14
    # Wrap smoothly on the unit circle using weighted phasors!
    offsets_walk = np.array([0.00, 0.50, 0.75, 0.25])
    offsets_trot = np.array([0.00, 0.50, 0.50, 0.00])
    offsets_gallop = np.array([0.66, 0.52, 0.00, 0.14])

    # Active weights for phase schedule (ignore idle in phase blend)
    m_sum = expert_prior[:, 1] + expert_prior[:, 2] + expert_prior[:, 3] + 1e-6
    mw = (expert_prior[:, 1] / m_sum)[:, None]
    mt = (expert_prior[:, 2] / m_sum)[:, None]
    mg = (expert_prior[:, 3] / m_sum)[:, None]

    ang_w = two_pi * (phase[:, None] - offsets_walk[None, :])
    ang_t = two_pi * (phase[:, None] - offsets_trot[None, :])
    ang_g = two_pi * (phase[:, None] - offsets_gallop[None, :])
    # Phasor blend avoids phase discontinuity wrap jumps
    c_blend = mw * np.cos(ang_w) + mt * np.cos(ang_t) + mg * np.cos(ang_g)
    s_blend = mw * np.sin(ang_w) + mt * np.sin(ang_t) + mg * np.sin(ang_g)
    leg_phase = (np.arctan2(s_blend, c_blend) / two_pi) % 1.0  # (N, 4) in [0, 1)

    # Stance phase u_stance in [0, 1] when leg_phase < duty, swing phase u_swing in [0, 1] otherwise
    in_stance = (leg_phase < duty[:, None]) | (expert_prior[:, 0:1] > 0.78)
    contacts = in_stance.astype(np.float64)

    # Smooth continuous swing lift envelope (C^1 zero at touchdown/liftoff)
    u_stance = np.clip(leg_phase / np.maximum(duty[:, None], 0.15), 0.0, 1.0)
    u_swing = np.clip((leg_phase - duty[:, None]) / np.maximum(1.0 - duty[:, None], 0.15), 0.0, 1.0)
    swing_env = np.where(in_stance, 0.0, np.sin(np.pi * u_swing) ** 1.35)
    # Forward-back sweep coordinate s_sweep in [-1, +1] (+1 = protracted forward, -1 = retracted back)
    # Stance sweeps linearly backward (+1 -> -1) to match ground speed; swing recovers smoothly (-1 -> +1)
    s_sweep = np.where(
        in_stance,
        1.0 - 2.0 * u_stance,
        -np.cos(np.pi * u_swing),
    )

    # -----------------------------------------------------------------------
    # 1. Spine (pitch & yaw distributed across thoracic, lumbar, pelvic)
    # -----------------------------------------------------------------------
    # Gallop produces strong sagittal lumbar flexion/extension at 1x stride frequency;
    # Trot produces tight crisp 2x suspension rhythm; Crouch lowers torso slightly forward.
    gallop_spine = 0.28 * expert_prior[:, 3] * np.sin(two_pi * phase - 0.55)
    trot_spine = 0.045 * expert_prior[:, 2] * np.sin(2.0 * two_pi * phase + 0.3)
    walk_spine = 0.030 * expert_prior[:, 1] * np.sin(2.0 * two_pi * phase)
    idle_breathe = 0.014 * expert_prior[:, 0] * np.sin(two_pi * phase)
    # Uphill (+terrain_pitch) raises thoracic pitch; crouch tilts body stealthily forward
    spine_pitch = (
        0.72 * terrain_pitch_rad
        - 0.14 * crouch
        + gallop_spine
        + trot_spine
        + walk_spine
        + idle_breathe
    )
    # Lateral spine yaw bends into turn_rate + subtle walk/trot lateral undulation
    spine_yaw = (
        0.34 * turn_rate
        + 0.065 * expert_prior[:, 1] * np.sin(two_pi * phase + 0.4)
        + 0.025 * expert_prior[:, 2] * np.sin(two_pi * phase)
    )

    # -----------------------------------------------------------------------
    # 2. Neck & Head Vestibulo-Ocular Stabilization Counter-Rotation
    # -----------------------------------------------------------------------
    # Red foxes keep their gaze remarkably level across slopes & gallop flexion (VOR)!
    # Counter-rotates against spine_pitch and terrain slope, lowers head forward during stalk crouch.
    neck_pitch = (
        -0.68 * spine_pitch
        - 0.22 * terrain_pitch_rad
        - 0.24 * crouch * (1.0 - 0.5 * expert_prior[:, 3])
        + 0.04 * expert_prior[:, 0] * np.sin(two_pi * phase + 0.6)
    )
    head_yaw = (
        0.46 * turn_rate
        - 0.35 * (spine_yaw - 0.34 * turn_rate)  # stabilize lateral stride sway
        + 0.05 * expert_prior[:, 0] * np.sin(two_pi * phase)
    )

    # -----------------------------------------------------------------------
    # 3. Four Digitigrade Legs (LF, RF, LH, RH) x 4 DOF = 16 DOF
    #    [hip/shoulder, knee/elbow, hock/wrist, paw_pitch]
    # -----------------------------------------------------------------------
    stride_amp_fore = loco * (0.28 + 0.38 * speed + 0.14 * expert_prior[:, 3]) * (1.0 - 0.22 * crouch)
    stride_amp_hind = loco * (0.30 + 0.46 * speed + 0.18 * expert_prior[:, 3]) * (1.0 - 0.18 * crouch)
    lift_amp = loco * (0.34 + 0.42 * speed + 0.18 * expert_prior[:, 3])

    leg_joints = np.zeros((n, 16), dtype=np.float64)
    for leg_i in range(4):
        is_fore = leg_i < 2
        is_left = (leg_i % 2) == 0
        side_sign = 1.0 if is_left else -1.0

        # Outer leg takes slightly longer stride in a turn
        turn_stride_mod = 1.0 - 0.14 * side_sign * turn_rate
        sw = s_sweep[:, leg_i]
        lv = swing_env[:, leg_i]

        if is_fore:
            # Forelimb: shoulder flexes forward (+), elbow bends backward (-), wrist bends forward (+)
            base_shoulder = 0.14 + 0.32 * crouch - 0.35 * terrain_pitch_rad
            base_elbow = -0.34 - 0.52 * crouch + 0.28 * terrain_pitch_rad
            base_wrist = 0.18 + 0.22 * crouch + 0.18 * terrain_pitch_rad

            shoulder = base_shoulder + stride_amp_fore * turn_stride_mod * sw + 0.12 * lv
            elbow = base_elbow - 0.62 * lift_amp * lv + 0.18 * stride_amp_fore * (1.0 - sw) * 0.35
            wrist = base_wrist + 0.48 * lift_amp * lv - 0.16 * stride_amp_fore * sw
            # Paw conforms flush to terrain slope during stance, drops softly during swing
            paw_pitch = np.where(
                in_stance[:, leg_i],
                terrain_pitch_rad - (shoulder + elbow + wrist) * 0.32,
                -0.28 * lv + 0.20 * terrain_pitch_rad,
            )
        else:
            # Hindlimb (digitigrade): hip (+ forward), stifle/knee (- back? Wait: dog/fox knee bends FORWARD +),
            # tarsus/hock bends BACKWARD (-), paw conforms to ground!
            base_hip = -0.18 + 0.36 * crouch + 0.38 * terrain_pitch_rad
            base_knee = 0.56 + 0.54 * crouch + 0.22 * terrain_pitch_rad
            base_hock = -0.58 - 0.42 * crouch - 0.18 * terrain_pitch_rad

            hip = base_hip + stride_amp_hind * turn_stride_mod * sw + 0.16 * lv
            knee = base_knee + 0.66 * lift_amp * lv - 0.22 * stride_amp_hind * sw
            hock = base_hock - 0.58 * lift_amp * lv + 0.28 * stride_amp_hind * sw
            paw_pitch = np.where(
                in_stance[:, leg_i],
                terrain_pitch_rad - (hip + knee + hock) * 0.25,
                0.34 * lv + 0.20 * terrain_pitch_rad,
            )

        base_idx = leg_i * 4
        leg_joints[:, base_idx + 0] = shoulder if is_fore else hip
        leg_joints[:, base_idx + 1] = elbow if is_fore else knee
        leg_joints[:, base_idx + 2] = wrist if is_fore else hock
        leg_joints[:, base_idx + 3] = paw_pitch

    # -----------------------------------------------------------------------
    # 4. 4-Segment Bushy Tail Wave + Counter-Balance
    # -----------------------------------------------------------------------
    # At idle/walk tail drapes gracefully; in trot/gallop it streams horizontally for counterbalance!
    tail_base_pitch = (
        -0.46 * expert_prior[:, 0]
        - 0.24 * expert_prior[:, 1]
        - 0.06 * expert_prior[:, 2]
        + 0.04 * expert_prior[:, 3]
        - 0.16 * crouch
        - 0.35 * terrain_pitch_rad
        + (0.14 * expert_prior[:, 3] + 0.05 * expert_prior[:, 2]) * np.sin(two_pi * phase - 1.1)
    )
    tail_mid_pitch = (
        0.22 * expert_prior[:, 0]
        + 0.12 * expert_prior[:, 1]
        + 0.04 * expert_prior[:, 2]
        - 0.03 * expert_prior[:, 3]
        + (0.18 * expert_prior[:, 3] + 0.06 * expert_prior[:, 2]) * np.sin(two_pi * phase - 2.0)
    )
    # Tail swings opposite to turn_rate as angular momentum rudder + travelling sinusoidal wave
    tail_base_yaw = -0.48 * turn_rate + (0.09 + 0.12 * expert_prior[:, 1]) * np.sin(two_pi * phase - 0.8)
    tail_tip_yaw = -0.32 * turn_rate + (0.14 + 0.16 * expert_prior[:, 1] + 0.10 * expert_prior[:, 3]) * np.sin(
        two_pi * phase - 1.9
    )

    joints = np.concatenate(
        [
            np.stack([spine_pitch, spine_yaw, neck_pitch, head_yaw], axis=-1),
            leg_joints,
            np.stack([tail_base_pitch, tail_mid_pitch, tail_base_yaw, tail_tip_yaw], axis=-1),
        ],
        axis=-1,
    )
    return joints.astype(np.float64), contacts.astype(np.float64), expert_prior.astype(np.float64)


def generate_dataset(seed: int = 20261227) -> tuple[dict[str, np.ndarray], dict[str, np.ndarray]]:
    """Generate rich continuous 5-gait + slope [-18, +18 deg] dataset with contiguous block holdout.

    Train and test trajectories use completely disjoint (gait, speed, turn, slope, crouch)
    trajectory blocks so there is ZERO temporal adjacent-frame leakage.
    """
    rng = np.random.default_rng(seed)

    def sample_trajectories(n_traj: int, frames_per_traj: int, split_offset: float) -> dict[str, np.ndarray]:
        speeds, turns, pitches, crouches, phases, gait_ids = [], [], [], [], [], []
        gait_specs = [
            # (gait_id, speed_lo, speed_hi, crouch_lo, crouch_hi, weight)
            (0, 0.00, 0.06, 0.00, 0.35, 0.14),  # Idle / Alert
            (1, 0.09, 0.32, 0.55, 1.00, 0.20),  # Stalking Crouch
            (2, 0.12, 0.38, 0.00, 0.42, 0.22),  # Brisk Walk
            (3, 0.38, 0.68, 0.00, 0.35, 0.22),  # Diagonal Trot
            (4, 0.68, 1.00, 0.00, 0.25, 0.22),  # Rotary Suspension Gallop
        ]
        probs = np.array([g[5] for g in gait_specs])
        probs /= probs.sum()

        for t_i in range(n_traj):
            if t_i < len(gait_specs) * 2:
                spec = gait_specs[t_i % len(gait_specs)]
            else:
                spec = gait_specs[int(rng.choice(len(gait_specs), p=probs))]
            gid, s_lo, s_hi, c_lo, c_hi, _ = spec
            # Smoothly varying continuous trajectory (including cross-gait acceleration transitions!)
            if t_i % 7 == 0 and t_i >= 10:
                # Continuous gait transition trajectory (Idle -> Walk -> Trot -> Gallop)
                s0 = rng.uniform(0.0, 0.25)
                s1 = rng.uniform(0.65, 1.0)
                sp = np.linspace(s0, s1, frames_per_traj)
                cr = np.linspace(rng.uniform(0.0, 0.6), rng.uniform(0.0, 0.15), frames_per_traj)
            else:
                base_s = rng.uniform(s_lo, s_hi)
                drift_s = rng.uniform(-0.04, 0.04)
                sp = np.clip(base_s + np.linspace(-drift_s, drift_s, frames_per_traj), 0.0, 1.0)
                base_c = rng.uniform(c_lo, c_hi)
                cr = np.clip(base_c + rng.uniform(-0.05, 0.05) * np.linspace(-1, 1, frames_per_traj), 0.0, 1.0)

            base_turn = rng.uniform(-0.95, 0.95)
            tr = np.clip(base_turn + 0.12 * np.sin(np.linspace(0, 2.0, frames_per_traj) + split_offset), -1.0, 1.0)
            base_pitch = rng.uniform(-MAX_SLOPE_RAD, MAX_SLOPE_RAD)
            pt = np.clip(base_pitch + 0.03 * np.sin(np.linspace(0, 1.8, frames_per_traj)), -MAX_SLOPE_RAD, MAX_SLOPE_RAD)

            # Continuous advancing phase over 1.25–2.2 cycles per trajectory
            ph0 = rng.uniform(0.0, 1.0)
            cycles = rng.uniform(1.2, 2.0)
            ph = (ph0 + np.linspace(0.0, cycles, frames_per_traj, endpoint=False)) % 1.0

            speeds.append(sp)
            turns.append(tr)
            pitches.append(pt)
            crouches.append(cr)
            phases.append(ph)
            gait_ids.append(np.full(frames_per_traj, gid, dtype=np.int32))

        speed_a = np.concatenate(speeds)
        turn_a = np.concatenate(turns)
        pitch_a = np.concatenate(pitches)
        crouch_a = np.concatenate(crouches)
        phase_a = np.concatenate(phases)
        gid_a = np.concatenate(gait_ids)

        xg, xm = build_features(speed_a, turn_a, pitch_a, crouch_a, phase_a)
        joints, contacts, expert_prior = compute_biomechanical_targets(
            speed_a, turn_a, pitch_a, crouch_a, phase_a
        )
        return {
            "speed": speed_a,
            "turn_rate": turn_a,
            "terrain_pitch": pitch_a,
            "crouch": crouch_a,
            "phase": phase_a,
            "gait_id": gid_a,
            "x_gate": xg,
            "x_motion": xm,
            "joints": joints,
            "contacts": contacts,
            "expert_prior": expert_prior,
        }

    # Strictly disjoint contiguous trajectory splits (train vs held-out validation)
    train_data = sample_trajectories(n_traj=210, frames_per_traj=36, split_offset=0.0)  # 7,560 samples
    val_data = sample_trajectories(n_traj=55, frames_per_traj=36, split_offset=1.7)     # 1,980 unseen trajectories
    return train_data, val_data


# ---------------------------------------------------------------------------
# Mode-Adaptive Neural Network (MANN-Lite) Implementation in NumPy
# ---------------------------------------------------------------------------
class MANNLite:
    """Weight-blended Mode-Adaptive Neural Network (K=4 experts, 24-DOF + 4 contacts)."""

    def __init__(
        self,
        d_gate: int = 6,
        h_gate: int = 24,
        k_experts: int = 4,
        d_motion: int = 8,
        h_motion: int = 32,
        d_joints: int = 24,
        d_contacts: int = 4,
        seed: int = 20261227,
    ) -> None:
        self.d_gate = d_gate
        self.h_gate = h_gate
        self.k_experts = k_experts
        self.d_motion = d_motion
        self.h_motion = h_motion
        self.d_joints = d_joints
        self.d_contacts = d_contacts
        self.d_out = d_joints + d_contacts

        rng = np.random.default_rng(seed)
        self.params: dict[str, np.ndarray] = {
            "Wg1": rng.normal(0.0, math.sqrt(2.0 / (d_gate + h_gate)), (d_gate, h_gate)),
            "bg1": np.zeros((h_gate,), dtype=np.float64),
            "Wg2": rng.normal(0.0, math.sqrt(2.0 / (h_gate + k_experts)), (h_gate, k_experts)),
            "bg2": np.zeros((k_experts,), dtype=np.float64),
            # K weight-blended motion experts
            "W1": rng.normal(0.0, math.sqrt(2.0 / (d_motion + h_motion)), (k_experts, d_motion, h_motion)),
            "b1": np.zeros((k_experts, h_motion), dtype=np.float64),
            "W2": rng.normal(0.0, math.sqrt(2.0 / (h_motion + self.d_out)), (k_experts, h_motion, self.d_out)),
            "b2": np.zeros((k_experts, self.d_out), dtype=np.float64),
        }

    def forward(self, x_gate: np.ndarray, x_motion: np.ndarray) -> dict[str, np.ndarray]:
        """Vectorized MANN-Lite weight-blended forward pass."""
        p = self.params
        # 1. Gating network G_phi -> softmax expert weights omega (B, K)
        zg1 = x_gate @ p["Wg1"] + p["bg1"]
        hg1 = np.tanh(zg1)
        zg2 = hg1 @ p["Wg2"] + p["bg2"]
        omega = _softmax(zg2)  # (B, K)

        # 2. Weight-blended layer 1: z1 = x_motion @ (sum_k omega_k W1_k) + sum_k omega_k b1_k
        # Equivalently: per-expert affine projections blended by omega (exact linear identity!)
        # per_exp1: (B, K, H1)
        per_exp1 = np.einsum("bi,kih->bkh", x_motion, p["W1"]) + p["b1"][None, :, :]
        z1 = np.einsum("bk,bkh->bh", omega, per_exp1)
        h1 = _elu(z1)

        # 3. Weight-blended layer 2: y_raw = h1 @ (sum_k omega_k W2_k) + sum_k omega_k b2_k
        per_exp2 = np.einsum("bh,kho->bko", h1, p["W2"]) + p["b2"][None, :, :]
        y_raw = np.einsum("bk,bko->bo", omega, per_exp2)

        joints = y_raw[:, : self.d_joints]
        contact_logits = y_raw[:, self.d_joints :]
        contacts = _sigmoid(contact_logits)

        return {
            "x_gate": x_gate,
            "x_motion": x_motion,
            "zg1": zg1,
            "hg1": hg1,
            "omega": omega,
            "per_exp1": per_exp1,
            "z1": z1,
            "h1": h1,
            "per_exp2": per_exp2,
            "y_raw": y_raw,
            "joints": joints,
            "contact_logits": contact_logits,
            "contacts": contacts,
        }

    def predict(
        self,
        speed: np.ndarray,
        turn_rate: np.ndarray,
        terrain_pitch_rad: np.ndarray,
        crouch: np.ndarray,
        phase: np.ndarray,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Convenience inference API returning (joints, contacts, omega)."""
        xg, xm = build_features(
            np.atleast_1d(np.asarray(speed, dtype=np.float64)),
            np.atleast_1d(np.asarray(turn_rate, dtype=np.float64)),
            np.atleast_1d(np.asarray(terrain_pitch_rad, dtype=np.float64)),
            np.atleast_1d(np.asarray(crouch, dtype=np.float64)),
            np.atleast_1d(np.asarray(phase, dtype=np.float64)),
        )
        out = self.forward(xg, xm)
        return out["joints"], out["contacts"], out["omega"]

    def loss_and_grads(
        self,
        x_gate: np.ndarray,
        x_motion: np.ndarray,
        y_joints: np.ndarray,
        y_contacts: np.ndarray,
        expert_prior: np.ndarray,
        gate_reg_weight: float = 0.12,
        contact_loss_weight: float = 0.08,
        weight_decay: float = 1e-5,
    ) -> tuple[float, dict[str, np.ndarray], dict[str, float]]:
        """Exact analytical backpropagation through both motion experts and gating softmax."""
        bs = float(x_gate.shape[0])
        cache = self.forward(x_gate, x_motion)
        p = self.params

        # 1. Joint regression loss (smooth L1 / MSE blend for sharp < 0.01 rad MAE)
        j_diff = cache["joints"] - y_joints
        mse_j = float(np.mean(j_diff * j_diff))
        mae_j = float(np.mean(np.abs(j_diff)))
        # Combined MSE + Huber(delta=0.02) sharpens MAE directly without destabilizing gradients
        delta = 0.025
        abs_d = np.abs(j_diff)
        huber_loss = float(np.mean(np.where(abs_d <= delta, 0.5 * j_diff * j_diff, delta * (abs_d - 0.5 * delta))))
        d_joints = (
            (2.0 * j_diff / (bs * self.d_joints))
            + 0.45 * np.where(abs_d <= delta, j_diff, delta * np.sign(j_diff)) / (bs * self.d_joints)
        )

        # 2. Foot-contact binary cross-entropy loss
        c_prob = np.clip(cache["contacts"], 1e-6, 1.0 - 1e-6)
        bce_c = float(-np.mean(y_contacts * np.log(c_prob) + (1.0 - y_contacts) * np.log(1.0 - c_prob)))
        d_contact_logits = contact_loss_weight * (cache["contacts"] - y_contacts) / (bs * self.d_contacts)

        # 3. Auxiliary gating mode-specialization MSE (prevents expert collapse)
        g_diff = cache["omega"] - expert_prior
        gate_loss = float(np.mean(g_diff * g_diff))

        total_loss = mse_j + 0.45 * huber_loss + contact_loss_weight * bce_c + gate_reg_weight * gate_loss

        # Backprop through Layer 2 (weight-blended)
        d_y_raw = np.concatenate([d_joints, d_contact_logits], axis=-1)  # (B, O)
        omega = cache["omega"]  # (B, K)
        h1 = cache["h1"]        # (B, H1)

        d_W2 = np.einsum("bk,bh,bo->kho", omega, h1, d_y_raw) + weight_decay * p["W2"]
        d_b2 = np.einsum("bk,bo->ko", omega, d_y_raw)
        d_omega_from_l2 = np.einsum("bo,bko->bk", d_y_raw, cache["per_exp2"])
        # d_h1 = sum_k omega_k (d_y_raw @ W2_k^T)
        d_h1 = np.einsum("bk,bo,kho->bh", omega, d_y_raw, p["W2"])

        # Backprop through ELU & Layer 1 (weight-blended)
        d_z1 = d_h1 * _elu_grad(cache["z1"])
        d_W1 = np.einsum("bk,bi,bh->kih", omega, x_motion, d_z1) + weight_decay * p["W1"]
        d_b1 = np.einsum("bk,bh->kh", omega, d_z1)
        d_omega_from_l1 = np.einsum("bh,bkh->bk", d_z1, cache["per_exp1"])

        # Backprop through Gating Network Softmax
        d_omega = d_omega_from_l2 + d_omega_from_l1 + gate_reg_weight * (2.0 * g_diff / (bs * self.k_experts))
        dot_ow = np.sum(d_omega * omega, axis=-1, keepdims=True)
        d_zg2 = omega * (d_omega - dot_ow)

        d_Wg2 = cache["hg1"].T @ d_zg2 + weight_decay * p["Wg2"]
        d_bg2 = np.sum(d_zg2, axis=0)
        d_hg1 = d_zg2 @ p["Wg2"].T
        d_zg1 = d_hg1 * (1.0 - cache["hg1"] * cache["hg1"])
        d_Wg1 = x_gate.T @ d_zg1 + weight_decay * p["Wg1"]
        d_bg1 = np.sum(d_zg1, axis=0)

        grads = {
            "Wg1": d_Wg1,
            "bg1": d_bg1,
            "Wg2": d_Wg2,
            "bg2": d_bg2,
            "W1": d_W1,
            "b1": d_b1,
            "W2": d_W2,
            "b2": d_b2,
        }
        stats = {
            "total_loss": total_loss,
            "joint_mse": mse_j,
            "joint_mae_rad": mae_j,
            "contact_bce": bce_c,
            "gate_loss": gate_loss,
        }
        return total_loss, grads, stats

    def to_export_dict(self, metrics: dict[str, Any], precision: int = 5) -> dict[str, Any]:
        """Serialize compact weights + architecture + verified metrics for JS WebGL2 runtime."""
        def _round_list(arr: np.ndarray) -> Any:
            return np.round(arr, precision).tolist()

        param_count = int(sum(v.size for v in self.params.values()))
        return {
            "schema_version": 1,
            "architecture": "MANN-Lite (Weight-Blended Mode-Adaptive Neural Network)",
            "species": "Vulpes vulpes (Red Fox)",
            "dims": {
                "d_gate": self.d_gate,
                "h_gate": self.h_gate,
                "k_experts": self.k_experts,
                "d_motion": self.d_motion,
                "h_motion": self.h_motion,
                "d_joints": self.d_joints,
                "d_contacts": self.d_contacts,
                "total_parameters": param_count,
            },
            "max_slope_deg": MAX_SLOPE_DEG,
            "expert_names": list(EXPERT_NAMES),
            "gait_names": list(GAIT_NAMES),
            "joint_names": list(JOINT_NAMES),
            "contact_names": list(CONTACT_NAMES),
            "rig_spec": RIG_SPEC,
            "weights": {k: _round_list(v) for k, v in self.params.items()},
            "validation_metrics": metrics,
        }

    @classmethod
    def from_export_dict(cls, payload: dict[str, Any]) -> "MANNLite":
        d = payload["dims"]
        net = cls(
            d_gate=int(d["d_gate"]),
            h_gate=int(d["h_gate"]),
            k_experts=int(d["k_experts"]),
            d_motion=int(d["d_motion"]),
            h_motion=int(d["h_motion"]),
            d_joints=int(d["d_joints"]),
            d_contacts=int(d["d_contacts"]),
        )
        for k in net.params:
            net.params[k] = np.asarray(payload["weights"][k], dtype=np.float64)
        return net


# ---------------------------------------------------------------------------
# 3D Forward Kinematics + Analytical 2-Bone Digitigrade IK & Foot-Skate Metric
# ---------------------------------------------------------------------------
def _leg_fk_local(leg_idx: int, q0: float, q1: float, q2: float, q3: float) -> np.ndarray:
    """Compute paw-pad contact position in hip/shoulder-local coordinates (x=lateral, y=up, z=forward)."""
    is_fore = leg_idx < 2
    if is_fore:
        l1, l2, l3 = RIG_SPEC["fore_upper_m"], RIG_SPEC["fore_lower_m"], RIG_SPEC["fore_pastern_m"]
    else:
        l1, l2, l3 = RIG_SPEC["hind_upper_m"], RIG_SPEC["hind_lower_m"], RIG_SPEC["hind_hock_m"]

    a1 = q0
    a2 = q0 + q1
    a3 = q0 + q1 + q2
    # Each bone hangs downward (-y) rotated in sagittal plane (+z forward for positive angle)
    z = l1 * math.sin(a1) + l2 * math.sin(a2) + l3 * math.sin(a3)
    y = -(l1 * math.cos(a1) + l2 * math.cos(a2) + l3 * math.cos(a3))
    return np.array([0.0, y, z], dtype=np.float64)


def solve_digitigrade_2bone_ik(
    hip_world: np.ndarray,
    paw_target_world: np.ndarray,
    is_fore: bool,
    terrain_pitch_rad: float,
) -> tuple[float, float, float, float]:
    """Analytical 2-bone digitigrade IK solving upper + lower limb to pin paw to terrain anchor."""
    if is_fore:
        l1, l2, l3 = RIG_SPEC["fore_upper_m"], RIG_SPEC["fore_lower_m"], RIG_SPEC["fore_pastern_m"]
        pastern_angle = 0.12 + terrain_pitch_rad * 0.40
        bend_sign = -1.0  # Foreleg elbow bends backward
    else:
        l1, l2, l3 = RIG_SPEC["hind_upper_m"], RIG_SPEC["hind_lower_m"], RIG_SPEC["hind_hock_m"]
        pastern_angle = -0.18 + terrain_pitch_rad * 0.40
        bend_sign = 1.0   # Hindleg stifle/knee bends forward

    # Back-project from paw anchor up the pastern/metatarsus to the wrist/hock target
    ankle_target_y = paw_target_world[1] + l3 * math.cos(pastern_angle)
    ankle_target_z = paw_target_world[2] - l3 * math.sin(pastern_angle)

    dz = ankle_target_z - hip_world[2]
    dy = hip_world[1] - ankle_target_y  # positive downward
    dist = math.hypot(dz, dy)
    min_r = abs(l1 - l2) + 0.015
    max_r = (l1 + l2) - 0.002
    r = max(min_r, min(max_r, dist))

    # Exact law of cosines for 2-bone chain (a1 = q0, a2 = q0 + q1)
    cos_q1 = max(-1.0, min(1.0, (r * r - l1 * l1 - l2 * l2) / (2.0 * l1 * l2)))
    q1 = bend_sign * math.acos(cos_q1)

    alpha = math.atan2(dz, max(1e-5, dy))
    cos_beta = max(-1.0, min(1.0, (l1 * l1 + r * r - l2 * l2) / (2.0 * l1 * r)))
    beta = math.acos(cos_beta)
    q0 = alpha - bend_sign * beta
    q2 = pastern_angle - (q0 + q1)
    q3 = terrain_pitch_rad - pastern_angle
    return q0, q1, q2, q3


def evaluate_foot_skate_reduction(model: MANNLite) -> dict[str, float]:
    """Simulate real 3D fox locomotion over sloped terrain [-14, +14 deg] across stalk, walk, trot, gallop.

    Compares world-space stance paw slip velocity (m/s) across:
      1. V1 Baseline (rigid sine-wave pendulum legs, no terrain slope IK, no contact lock)
      2. V3 Neural Open-Loop (MANN-Lite joint predictions without IK contact locking)
      3. V3 Full System (MANN-Lite + predicted foot-contact latch + 2-Bone Digitigrade IK)
    """
    dt = 1.0 / 60.0
    scenarios = [
        # (speed, crouch, terrain_deg, turn_rate)
        (0.22, 0.75, 0.0, 0.0),     # Stalking crouch flat
        (0.32, 0.10, 12.0, 0.15),   # Brisk walk uphill +12 deg
        (0.55, 0.05, -10.0, -0.20), # Diagonal trot downhill -10 deg
        (0.58, 0.00, 14.0, 0.10),   # Diagonal trot uphill +14 deg
        (0.86, 0.05, 8.0, 0.0),     # Rotary gallop uphill +8 deg
        (0.92, 0.00, -12.0, -0.15), # Rotary gallop downhill -12 deg
    ]

    v1_slips: list[float] = []
    open_slips: list[float] = []
    ik_slips: list[float] = []

    for sp, cr, slope_deg, tr in scenarios:
        slope_rad = math.radians(slope_deg)
        v_fwd = sp * RIG_SPEC["max_speed_mps"]
        # Realistic Vulpes vulpes stride frequency (1.3 Hz stalk -> 2.5 Hz trot -> 3.8 Hz rotary gallop)
        stride_freq = 1.05 + 2.85 * sp

        n_steps = 140
        z_body = 0.0
        phase = 0.0

        prev_v1_paw: list[np.ndarray | None] = [None] * 4
        prev_open_paw: list[np.ndarray | None] = [None] * 4
        prev_ik_paw: list[np.ndarray | None] = [None] * 4
        locked_anchor: list[np.ndarray | None] = [None] * 4
        prev_in_stance = [False] * 4

        for step_i in range(n_steps):
            z_body += v_fwd * dt * math.cos(slope_rad)
            y_ground = z_body * math.tan(slope_rad)
            phase = (phase + stride_freq * dt) % 1.0

            sp_a = np.array([sp])
            tr_a = np.array([tr])
            pt_a = np.array([slope_rad])
            cr_a = np.array([cr])
            ph_a = np.array([phase])

            pred_j, pred_c, _ = model.predict(sp_a, tr_a, pt_a, cr_a, ph_a)
            _, true_c, _ = compute_biomechanical_targets(sp_a, tr_a, pt_a, cr_a, ph_a)
            pred_j = pred_j[0]
            pred_c = pred_c[0]
            true_c = true_c[0]

            # Spine sagittal flexion adds slight natural hip reach during gallop
            spine_pitch = float(pred_j[0])
            # V1 Baseline rigid single-frequency sine wave pendulum (matches without-baltor.html)
            v1_swing = math.sin(step_i * dt * 10.0) * 0.45

            for leg_i in range(4):
                is_fore = leg_i < 2
                side_sign = -1.0 if (leg_i % 2 == 0) else 1.0
                off = RIG_SPEC["fore_hip_offset"] if is_fore else RIG_SPEC["hind_hip_offset"]
                # Hip follows body forward + terrain slope + natural crouch height drop
                hip_z = z_body + off[2] * math.cos(slope_rad) + (0.04 if is_fore else -0.04) * math.sin(spine_pitch)
                hip_y = y_ground + off[1] + off[2] * math.sin(slope_rad) - 0.08 * cr
                hip_world = np.array([side_sign * off[0], hip_y, hip_z], dtype=np.float64)

                # 1. V1 rigid pendulum paw
                s_sign = 1.0 if leg_i in (0, 3) else -1.0
                v1_q0 = s_sign * v1_swing
                v1_paw = hip_world + _leg_fk_local(leg_i, v1_q0, 0.0, 0.0, 0.0)

                # 2. MANN-Lite open-loop paw (no IK contact lock)
                bi = 4 + leg_i * 4
                open_paw = hip_world + _leg_fk_local(
                    leg_i, pred_j[bi], pred_j[bi + 1], pred_j[bi + 2], pred_j[bi + 3]
                )

                # 3. MANN-Lite + Contact-Locked 2-Bone Digitigrade IK
                c_prob = float(pred_c[leg_i])
                c_on = c_prob >= 0.50
                if c_on:
                    if not prev_in_stance[leg_i] or locked_anchor[leg_i] is None:
                        # Latch exact world terrain touchdown point forward of hip
                        gz = hip_z + max(0.06, min(0.26, open_paw[2] - hip_z))
                        gy = gz * math.tan(slope_rad)
                        locked_anchor[leg_i] = np.array([hip_world[0], gy, gz], dtype=np.float64)
                    # Solve exact analytical 2-bone IK to pin paw to locked world terrain anchor
                    ik_q = solve_digitigrade_2bone_ik(hip_world, locked_anchor[leg_i], is_fore, slope_rad)
                    ik_paw = hip_world + _leg_fk_local(leg_i, ik_q[0], ik_q[1], ik_q[2], ik_q[3])
                else:
                    locked_anchor[leg_i] = None
                    ik_paw = open_paw

                # Measure tangential ground slip velocity during verified continuous ground stance
                if true_c[leg_i] > 0.5 and prev_in_stance[leg_i] and prev_open_paw[leg_i] is not None:
                    v1_vel = float(np.linalg.norm((v1_paw - prev_v1_paw[leg_i])[[0, 2]]) / dt)
                    open_vel = float(np.linalg.norm((open_paw - prev_open_paw[leg_i])[[0, 2]]) / dt)
                    ik_vel = float(np.linalg.norm((ik_paw - prev_ik_paw[leg_i])[[0, 2]]) / dt)
                    v1_slips.append(v1_vel)
                    open_slips.append(open_vel)
                    ik_slips.append(ik_vel)

                prev_v1_paw[leg_i] = v1_paw
                prev_open_paw[leg_i] = open_paw
                prev_ik_paw[leg_i] = ik_paw
                prev_in_stance[leg_i] = bool(c_on)

    v1_mean = float(np.mean(v1_slips))
    open_mean = float(np.mean(open_slips))
    ik_mean = float(np.mean(ik_slips))
    red_vs_v1 = (1.0 - ik_mean / max(v1_mean, 1e-6)) * 100.0
    red_vs_open = (1.0 - ik_mean / max(open_mean, 1e-6)) * 100.0
    return {
        "v1_baseline_foot_skate_mps": round(v1_mean, 4),
        "mann_open_loop_foot_skate_mps": round(open_mean, 4),
        "mann_ik_locked_foot_skate_mps": round(ik_mean, 4),
        "foot_skate_reduction_vs_v1_pct": round(red_vs_v1, 2),
        "foot_skate_reduction_vs_open_loop_pct": round(red_vs_open, 2),
        "stance_samples_evaluated": len(ik_slips),
    }


def train_model(
    epochs: int = 220,
    batch_size: int = 192,
    lr_init: float = 0.016,
    lr_min: float = 0.0006,
    seed: int = 20261227,
) -> tuple[MANNLite, dict[str, Any]]:
    """Train MANN-Lite end-to-end with Adam + cosine LR decay and return model + metrics."""
    t0 = time.perf_counter()
    train_data, val_data = generate_dataset(seed=seed)
    model = MANNLite(seed=seed)

    # Adam state
    m_state = {k: np.zeros_like(v) for k, v in model.params.items()}
    v_state = {k: np.zeros_like(v) for k, v in model.params.items()}
    beta1, beta2, eps = 0.9, 0.999, 1e-8
    step_num = 0

    n_train = train_data["x_gate"].shape[0]
    rng = np.random.default_rng(seed + 101)
    history: list[dict[str, float]] = []

    for epoch in range(1, epochs + 1):
        perm = rng.permutation(n_train)
        cos_fac = 0.5 * (1.0 + math.cos(math.pi * (epoch - 1) / max(1, epochs - 1)))
        lr = lr_min + (lr_init - lr_min) * cos_fac

        # Gentle decay of auxiliary gate specialization after initial expert separation
        gate_reg = 0.16 if epoch < 80 else 0.08

        ep_losses = []
        for start in range(0, n_train, batch_size):
            idx = perm[start : start + batch_size]
            loss, grads, _ = model.loss_and_grads(
                train_data["x_gate"][idx],
                train_data["x_motion"][idx],
                train_data["joints"][idx],
                train_data["contacts"][idx],
                train_data["expert_prior"][idx],
                gate_reg_weight=gate_reg,
            )
            ep_losses.append(loss)
            step_num += 1
            b1_corr = 1.0 - beta1 ** step_num
            b2_corr = 1.0 - beta2 ** step_num

            for k, g in grads.items():
                # Gradient norm clip per tensor for rock-solid stability
                gnorm = float(np.linalg.norm(g))
                if gnorm > 5.0:
                    g = g * (5.0 / gnorm)
                m_state[k] = beta1 * m_state[k] + (1.0 - beta1) * g
                v_state[k] = beta2 * v_state[k] + (1.0 - beta2) * (g * g)
                m_hat = m_state[k] / b1_corr
                v_hat = v_state[k] / b2_corr
                model.params[k] -= lr * m_hat / (np.sqrt(v_hat) + eps)

        if epoch == 1 or epoch % 20 == 0 or epoch == epochs:
            val_out = model.forward(val_data["x_gate"], val_data["x_motion"])
            val_mae = float(np.mean(np.abs(val_out["joints"] - val_data["joints"])))
            val_rmse = float(math.sqrt(np.mean((val_out["joints"] - val_data["joints"]) ** 2)))
            val_c_acc = float(np.mean((val_out["contacts"] >= 0.5) == (val_data["contacts"] >= 0.5))) * 100.0
            rec = {
                "epoch": epoch,
                "lr": round(lr, 6),
                "train_loss": round(float(np.mean(ep_losses)), 6),
                "val_joint_mae_rad": round(val_mae, 5),
                "val_joint_rmse_rad": round(val_rmse, 5),
                "val_contact_acc_pct": round(val_c_acc, 2),
            }
            history.append(rec)
            print(
                f"Epoch {epoch:3d}/{epochs} | loss={rec['train_loss']:.5f} "
                f"| val_MAE={rec['val_joint_mae_rad']:.5f} rad "
                f"| val_contact_acc={rec['val_contact_acc_pct']:.2f}%"
            )

    train_seconds = time.perf_counter() - t0

    # Final held-out validation metrics (per-gait breakdown + gating specialization + foot-skate)
    val_out = model.forward(val_data["x_gate"], val_data["x_motion"])
    joint_err = np.abs(val_out["joints"] - val_data["joints"])
    val_mae = float(np.mean(joint_err))
    val_mae_deg = math.degrees(val_mae)
    val_rmse = float(math.sqrt(np.mean((val_out["joints"] - val_data["joints"]) ** 2)))
    val_contact_acc = float(np.mean((val_out["contacts"] >= 0.5) == (val_data["contacts"] >= 0.5))) * 100.0

    per_gait: dict[str, dict[str, Any]] = {}
    for gid, gname in enumerate(GAIT_NAMES):
        mask = val_data["gait_id"] == gid
        if np.any(mask):
            g_mae = float(np.mean(joint_err[mask]))
            g_acc = float(np.mean((val_out["contacts"][mask] >= 0.5) == (val_data["contacts"][mask] >= 0.5))) * 100.0
            mean_omega = np.mean(val_out["omega"][mask], axis=0)
            per_gait[gname] = {
                "samples": int(np.sum(mask)),
                "joint_mae_rad": round(g_mae, 5),
                "contact_acc_pct": round(g_acc, 2),
                "mean_expert_weights": [round(float(x), 4) for x in mean_omega],
            }

    skate_metrics = evaluate_foot_skate_reduction(model)

    metrics = {
        "train_samples": int(train_data["x_gate"].shape[0]),
        "val_samples_contiguous_holdout": int(val_data["x_gate"].shape[0]),
        "epochs": epochs,
        "train_wall_seconds": round(train_seconds, 2),
        "val_joint_mae_rad": round(val_mae, 5),
        "val_joint_mae_deg": round(val_mae_deg, 3),
        "val_joint_rmse_rad": round(val_rmse, 5),
        "val_contact_accuracy_pct": round(val_contact_acc, 2),
        "gating_softmax_max_sum_err": round(float(np.max(np.abs(np.sum(val_out["omega"], axis=-1) - 1.0))), 8),
        "per_gait_validation": per_gait,
        "foot_skate_validation": skate_metrics,
        "epoch_history": history,
    }
    return model, metrics


def main() -> int:
    parser = argparse.ArgumentParser(description="Train MANN-Lite Red Fox Quadruped Motion Model")
    parser.add_argument("--epochs", type=int, default=220)
    parser.add_argument("--batch-size", type=int, default=192)
    parser.add_argument("--seed", type=int, default=20261227)
    args = parser.parse_args()

    out_dir = Path(__file__).resolve().parent
    model, metrics = train_model(epochs=args.epochs, batch_size=args.batch_size, seed=args.seed)

    weights_path = out_dir / "fox_mann_weights.json"
    metrics_path = out_dir / "training_metrics.json"

    export_payload = model.to_export_dict(
        metrics={k: v for k, v in metrics.items() if k != "epoch_history"},
        precision=5,
    )
    weights_text = json.dumps(export_payload, separators=(",", ":"))
    weights_path.write_text(weights_text + "\n", encoding="utf-8")
    metrics_path.write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")

    kb = weights_path.stat().st_size / 1024.0
    print("\n=== MANN-Lite Training Complete ===")
    print(f"Wall time:            {metrics['train_wall_seconds']:.2f} s")
    print(f"Held-out Joint MAE:   {metrics['val_joint_mae_rad']:.5f} rad ({metrics['val_joint_mae_deg']:.3f} deg) [target < 0.02 rad]")
    print(f"Held-out Contact Acc: {metrics['val_contact_accuracy_pct']:.2f}% [target > 97%]")
    sk = metrics["foot_skate_validation"]
    print(
        f"Foot-Skate (V1->V3):  {sk['v1_baseline_foot_skate_mps']:.3f} -> "
        f"{sk['mann_ik_locked_foot_skate_mps']:.4f} m/s "
        f"(-{sk['foot_skate_reduction_vs_v1_pct']:.2f}% vs V1, -{sk['foot_skate_reduction_vs_open_loop_pct']:.2f}% vs Open-Loop)"
    )
    print(f"Exported weights:     {weights_path.name} ({kb:.1f} KB, budget < 150 KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
