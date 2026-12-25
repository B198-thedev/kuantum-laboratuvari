"""Exact statevector and density-matrix simulation primitives.

Designed to power both 'God Mode' (live amplitude & phase inspection)
and 'Detector Mode' (shot-based statistical sampling with optional noise).
"""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np


SQRT2_INV = 1.0 / np.sqrt(2.0)


def hadamard() -> np.ndarray:
    """Return the 2x2 Hadamard gate."""
    return SQRT2_INV * np.array([[1.0, 1.0], [1.0, -1.0]], dtype=np.complex128)


def beam_splitter(reflectivity: float = 0.5) -> np.ndarray:
    """Return a 2x2 lossless optical beam-splitter unitary.

    State |0> = Upper arm, |1> = Lower arm.
    For reflectivity R (0..1), transmission T = 1 - R:
        |0> -> sqrt(T)|0> + i*sqrt(R)|1>
        |1> -> i*sqrt(R)|0> + sqrt(T)|1>
    At R = 0.5 (50/50 beam splitter), both arms split equally with a pi/2
    phase shift on reflection, matching real optical beam splitters.
    """
    r = float(np.clip(reflectivity, 0.0, 1.0))
    t = 1.0 - r
    sr = np.sqrt(r)
    st = np.sqrt(t)
    return np.array(
        [
            [st, 1j * sr],
            [1j * sr, st],
        ],
        dtype=np.complex128,
    )


def phase_gate(phi_rad: float) -> np.ndarray:
    """Apply phase shift exp(i * phi) to the upper arm |0> relative to |1>."""
    return np.array(
        [
            [np.exp(1j * phi_rad), 0.0],
            [0.0, 1.0],
        ],
        dtype=np.complex128,
    )


def apply_dephasing(rho: np.ndarray, gamma: float) -> np.ndarray:
    """Apply pure dephasing channel to a 2x2 density matrix.

    gamma = 0.0 -> perfectly coherent quantum state
    gamma = 1.0 -> complete loss of phase coherence (classical mixture)
    """
    g = float(np.clip(gamma, 0.0, 1.0))
    out = rho.copy()
    out[0, 1] *= 1.0 - g
    out[1, 0] *= 1.0 - g
    return out


@dataclass
class MachZehnderResult:
    """Complete snapshot of a Mach-Zehnder + Bomb Tester run."""

    # Amplitudes at each stage (pure statevector when noise == 0 & no bomb collapse)
    psi_in: np.ndarray
    psi_after_bs1: np.ndarray
    psi_after_arms: np.ndarray
    psi_after_bs2: np.ndarray

    # Arm probabilities (Upper |0>, Lower |1>) after BS1 & phase/bomb
    p_upper_arm: float
    p_lower_arm: float

    # Phase difference between Upper and Lower arms in radians (-pi..pi)
    relative_phase_rad: float

    # Final outcome probabilities
    p_d1: float
    p_d2: float
    p_bomb_exploded: float

    # Interference visibility (0 = classical / collapsed, 1 = full quantum wave)
    coherence: float


def simulate_mach_zehnder(
    phi_deg: float,
    bs1_reflectivity: float = 0.5,
    bs2_reflectivity: float = 0.5,
    bomb_present: bool = False,
    bomb_active: bool = True,
    dephasing: float = 0.0,
) -> MachZehnderResult:
    """Simulate a single-photon Mach-Zehnder interferometer.

    Conventions:
      - Photon enters in Upper port |0>.
      - BS1 splits photon into Upper |0> and Lower |1> arms.
      - Upper arm |0> passes through phase shifter exp(i * phi).
      - Lower arm |1> optionally contains an Elitzur-Vaidman bomb/detector:
          * If bomb_present and bomb_active:
              With probability |psi_lower|^2, the photon hits the bomb -> BOOM.
              With probability |psi_upper|^2, the photon took the upper arm ->
              the wave collapses to |0> (no interference at BS2!).
          * If bomb_present and not bomb_active (dud / bozuk bomba):
              Photon passes through unaffected, preserving interference.
      - BS2 recombines the arms into detectors D1 (|0>) and D2 (|1>).
    """
    phi_rad = np.deg2rad(phi_deg)
    bs1 = beam_splitter(bs1_reflectivity)
    bs2 = beam_splitter(bs2_reflectivity)
    p_gate = phase_gate(phi_rad)

    psi_in = np.array([1.0, 0.0], dtype=np.complex128)
    psi_after_bs1 = bs1 @ psi_in
    psi_after_arms = p_gate @ psi_after_bs1

    p_upper = float(np.abs(psi_after_arms[0]) ** 2)
    p_lower = float(np.abs(psi_after_arms[1]) ** 2)

    # Relative phase between upper and lower arm
    if p_upper > 1e-12 and p_lower > 1e-12:
        rel_phase = float(np.angle(psi_after_arms[0] * np.conj(psi_after_arms[1])))
    else:
        rel_phase = 0.0

    if bomb_present and bomb_active:
        # Elitzur-Vaidman interaction-free measurement:
        # Branch 1 (prob = p_lower): photon hits bomb -> explosion.
        p_bomb = p_lower
        # Branch 2 (prob = p_upper): photon survives in pure |0> state -> hits BS2.
        psi_surviving = np.array([1.0, 0.0], dtype=np.complex128)
        psi_out_surviving = bs2 @ psi_surviving
        # Conditioned on survival, probabilities at D1 (|1> constructive) and D2 (|0> dark):
        p_d1_given_surv = float(np.abs(psi_out_surviving[1]) ** 2)
        p_d2_given_surv = float(np.abs(psi_out_surviving[0]) ** 2)

        p_d1 = p_upper * p_d1_given_surv
        p_d2 = p_upper * p_d2_given_surv
        psi_after_bs2 = np.sqrt(p_upper) * np.array(
            [psi_out_surviving[1], psi_out_surviving[0]], dtype=np.complex128
        )
        coherence = 0.0
    else:
        p_bomb = 0.0
        # Density matrix evolution to support dephasing noise cleanly
        rho = np.outer(psi_after_arms, np.conj(psi_after_arms))
        rho_noisy = apply_dephasing(rho, dephasing)
        coherence = float(
            min(1.0, (2.0 * np.abs(rho_noisy[0, 1])) / max(1e-12, 2.0 * np.sqrt(p_upper * p_lower)))
        ) if (p_upper > 1e-9 and p_lower > 1e-9) else 0.0

        rho_out = bs2 @ rho_noisy @ bs2.conj().T
        # D1 = |1> (constructive at phi=0), D2 = |0> (dark port at phi=0)
        p_d1 = float(np.real(rho_out[1, 1]))
        p_d2 = float(np.real(rho_out[0, 0]))
        raw_bs2 = bs2 @ psi_after_arms
        psi_after_bs2 = np.array([raw_bs2[1], raw_bs2[0]], dtype=np.complex128)

    # Normalize tiny floating-point drift
    total = p_d1 + p_d2 + p_bomb
    if total > 0:
        p_d1 /= total
        p_d2 /= total
        p_bomb /= total

    return MachZehnderResult(
        psi_in=psi_in,
        psi_after_bs1=psi_after_bs1,
        psi_after_arms=psi_after_arms,
        psi_after_bs2=psi_after_bs2,
        p_upper_arm=p_upper,
        p_lower_arm=p_lower,
        relative_phase_rad=rel_phase,
        p_d1=p_d1,
        p_d2=p_d2,
        p_bomb_exploded=p_bomb,
        coherence=coherence,
    )


def sample_outcomes(
    probs: list[float],
    shots: int,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Sample discrete detector counts from a probability distribution."""
    if rng is None:
        rng = np.random.default_rng()
    p = np.asarray(probs, dtype=np.float64)
    p = np.maximum(p, 0.0)
    p /= p.sum()
    return rng.multinomial(shots, p)


# ---------------------------------------------------------------------------
# Masa 2: Bell / CHSH Entanglement Simulation
# ---------------------------------------------------------------------------

def bell_correlation(
    theta_a_deg: float,
    theta_b_deg: float,
    visibility: float = 1.0,
    classical_mode: bool = False,
) -> float:
    """Return theoretical correlation E(a, b) in [-1, 1] for spin-1/2 Bell pair |Phi+>.

    - Quantum (Werner state with visibility V = 1 - noise):
        E_Q(a, b) = V * cos(a - b)
    - Classical Local Hidden Variable (shared random unit vector lambda):
        E_C(a, b) = V * (1 - 2 * |delta| / 180), where delta in [0, 180].
    """
    v = float(np.clip(visibility, 0.0, 1.0))
    diff = abs((theta_a_deg - theta_b_deg) % 360.0)
    if diff > 180.0:
        diff = 360.0 - diff

    if classical_mode:
        return v * (1.0 - 2.0 * (diff / 180.0))
    return v * float(np.cos(np.deg2rad(diff)))


def bell_joint_probabilities(
    theta_a_deg: float,
    theta_b_deg: float,
    visibility: float = 1.0,
    classical_mode: bool = False,
) -> tuple[float, float, float, float]:
    """Return (P(++), P(+-), P(-+), P(--)) for Alice & Bob outcomes in {+1, -1}."""
    e_ab = bell_correlation(theta_a_deg, theta_b_deg, visibility, classical_mode)
    p_same = 0.25 * (1.0 + e_ab)
    p_diff = 0.25 * (1.0 - e_ab)
    return (p_same, p_diff, p_diff, p_same)


@dataclass
class CHSHResult:
    """Theoretical and optionally sampled CHSH experiment results."""

    e_ab: float
    e_ab_prime: float
    e_a_prime_b: float
    e_a_prime_b_prime: float
    s_value: float
    violates_bell: bool


def evaluate_chsh_theoretical(
    a_deg: float,
    a_prime_deg: float,
    b_deg: float,
    b_prime_deg: float,
    visibility: float = 1.0,
    classical_mode: bool = False,
) -> CHSHResult:
    """Compute exact CHSH value S = |E(a,b) - E(a,b') + E(a',b) + E(a',b')|."""
    e_ab = bell_correlation(a_deg, b_deg, visibility, classical_mode)
    e_abp = bell_correlation(a_deg, b_prime_deg, visibility, classical_mode)
    e_apb = bell_correlation(a_prime_deg, b_deg, visibility, classical_mode)
    e_apbp = bell_correlation(a_prime_deg, b_prime_deg, visibility, classical_mode)
    s_val = abs(e_ab - e_abp + e_apb + e_apbp)
    return CHSHResult(
        e_ab=e_ab,
        e_ab_prime=e_abp,
        e_a_prime_b=e_apb,
        e_a_prime_b_prime=e_apbp,
        s_value=s_val,
        violates_bell=s_val > 2.0 + 1e-9,
    )


def sample_chsh_counts(
    a_deg: float,
    a_prime_deg: float,
    b_deg: float,
    b_prime_deg: float,
    shots_per_setting: int,
    visibility: float = 1.0,
    classical_mode: bool = False,
    rng: np.random.Generator | None = None,
) -> tuple[np.ndarray, CHSHResult]:
    """Sample all 4 CHSH angle pairs and return (counts_4x4, empirical CHSHResult)."""
    if rng is None:
        rng = np.random.default_rng()

    pairs = [
        (a_deg, b_deg),
        (a_deg, b_prime_deg),
        (a_prime_deg, b_deg),
        (a_prime_deg, b_prime_deg),
    ]
    counts = np.zeros((4, 4), dtype=np.int64)
    corrs: list[float] = []

    for idx, (ta, tb) in enumerate(pairs):
        probs = list(bell_joint_probabilities(ta, tb, visibility, classical_mode))
        c = sample_outcomes(probs, shots_per_setting, rng)
        counts[idx] = c
        n = int(c.sum())
        if n > 0:
            corrs.append(float((c[0] + c[3] - c[1] - c[2]) / n))
        else:
            corrs.append(0.0)

    s_emp = abs(corrs[0] - corrs[1] + corrs[2] + corrs[3])
    return counts, CHSHResult(
        e_ab=corrs[0],
        e_ab_prime=corrs[1],
        e_a_prime_b=corrs[2],
        e_a_prime_b_prime=corrs[3],
        s_value=s_emp,
        violates_bell=s_emp > 2.0,
    )


# ---------------------------------------------------------------------------
# Masa 3: Quantum Teleportation & Delayed-Choice Quantum Eraser
# ---------------------------------------------------------------------------

def single_qubit_state(theta_deg: float, phi_deg: float) -> np.ndarray:
    """Return |psi> = cos(theta/2)|0> + exp(i*phi)*sin(theta/2)|1>."""
    th = np.deg2rad(theta_deg)
    ph = np.deg2rad(phi_deg)
    return np.array(
        [np.cos(th / 2.0), np.exp(1j * ph) * np.sin(th / 2.0)],
        dtype=np.complex128,
    )


def bloch_vector(psi: np.ndarray) -> tuple[float, float, float]:
    """Return Bloch sphere coordinates (x, y, z) for a normalized 1-qubit state."""
    a, b = complex(psi[0]), complex(psi[1])
    x = float(2.0 * np.real(np.conj(a) * b))
    y = float(2.0 * np.imag(np.conj(a) * b))
    z = float(np.abs(a) ** 2 - np.abs(b) ** 2)
    return x, y, z


@dataclass
class TeleportationResult:
    """Full 3-qubit statevector trace for quantum teleportation."""

    psi_source: np.ndarray          # Alice's original qubit
    rho_bob_before: np.ndarray      # Bob's state before receiving classical bits (mixed I/2)
    rho_bob_after: np.ndarray       # Bob's final state after Pauli correction & noise
    m0: int                         # Alice's first measurement bit (Z-basis after H)
    m1: int                         # Alice's second measurement bit (CNOT target)
    outcome_probs: list[float]      # Probabilities of (00, 01, 10, 11)
    fidelity_before: float          # Overlap with |psi> before correction
    fidelity_after: float           # Overlap with |psi> after correction
    correction_label: str           # e.g. "I", "X", "Z", "XZ"


def simulate_teleportation(
    theta_deg: float,
    phi_deg: float,
    noise: float = 0.0,
    forced_bits: tuple[int, int] | None = None,
    rng: np.random.Generator | None = None,
) -> TeleportationResult:
    """Simulate exact 3-qubit quantum teleportation protocol (q0=Alice msg, q1=Alice Bell, q2=Bob).

    Applies depolarizing noise to the entangled channel shared between Alice and Bob.
    """
    if rng is None:
        rng = np.random.default_rng()

    psi_s = single_qubit_state(theta_deg, phi_deg)
    rho_s = np.outer(psi_s, np.conj(psi_s))

    # Build Bell pair |Phi+> = (|00> + |11>)/sqrt(2) mixed with noise (Werner state)
    bell = np.array([1.0, 0.0, 0.0, 1.0], dtype=np.complex128) * SQRT2_INV
    rho_bell_pure = np.outer(bell, np.conj(bell))
    p_noise = float(np.clip(noise, 0.0, 1.0))
    rho_bell = (1.0 - p_noise) * rho_bell_pure + p_noise * 0.25 * np.eye(4, dtype=np.complex128)

    # Initial 3-qubit density matrix (8x8): q0 x q1 x q2
    rho_0 = np.kron(rho_s, rho_bell)

    # Gates: CNOT(q0->q1) x I, then H(q0) x I x I
    cnot_01 = np.zeros((8, 8), dtype=np.complex128)
    for i in range(8):
        q0 = (i >> 2) & 1
        q1 = (i >> 1) & 1
        q2 = i & 1
        new_q1 = q1 ^ q0
        j = (q0 << 2) | (new_q1 << 1) | q2
        cnot_01[j, i] = 1.0

    h_0 = np.kron(hadamard(), np.eye(4, dtype=np.complex128))
    u_alice = h_0 @ cnot_01
    rho_1 = u_alice @ rho_0 @ u_alice.conj().T

    # Reduced density matrix of Bob (q2) BEFORE classical communication
    rho_bob_before = np.zeros((2, 2), dtype=np.complex128)
    for m in range(4):
        idx = [m * 2, m * 2 + 1]
        rho_bob_before += rho_1[np.ix_(idx, idx)]

    # Measure Alice's qubits (q0, q1) -> 4 outcomes (00, 01, 10, 11)
    probs: list[float] = []
    cond_rhos: list[np.ndarray] = []
    for m in range(4):
        idx = [m * 2, m * 2 + 1]
        block = rho_1[np.ix_(idx, idx)]
        pr = float(np.real(np.trace(block)))
        probs.append(max(0.0, pr))
        if pr > 1e-12:
            cond_rhos.append(block / pr)
        else:
            cond_rhos.append(0.5 * np.eye(2, dtype=np.complex128))

    p_sum = sum(probs)
    if p_sum > 0:
        probs = [p / p_sum for p in probs]

    if forced_bits is not None:
        m0, m1 = forced_bits[0] & 1, forced_bits[1] & 1
        outcome_idx = (m0 << 1) | m1
    else:
        outcome_idx = int(rng.choice(4, p=probs))
        m0 = (outcome_idx >> 1) & 1
        m1 = outcome_idx & 1

    rho_bob_cond = cond_rhos[outcome_idx]

    # Bob applies correction: X^{m1} then Z^{m0}
    pauli_x = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.complex128)
    pauli_z = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128)
    corr = np.eye(2, dtype=np.complex128)
    label_parts: list[str] = []
    if m1 == 1:
        corr = pauli_x @ corr
        label_parts.append("X")
    if m0 == 1:
        corr = pauli_z @ corr
        label_parts.append("Z")
    corr_label = " ".join(label_parts) if label_parts else "I (Gerek yok)"

    rho_bob_after = corr @ rho_bob_cond @ corr.conj().T

    fid_before = float(np.real(np.conj(psi_s) @ rho_bob_before @ psi_s))
    fid_after = float(np.real(np.conj(psi_s) @ rho_bob_after @ psi_s))

    return TeleportationResult(
        psi_source=psi_s,
        rho_bob_before=rho_bob_before,
        rho_bob_after=rho_bob_after,
        m0=m0,
        m1=m1,
        outcome_probs=probs,
        fidelity_before=float(np.clip(fid_before, 0.0, 1.0)),
        fidelity_after=float(np.clip(fid_after, 0.0, 1.0)),
        correction_label=corr_label,
    )


def simulate_quantum_eraser(
    phi_deg: float,
    eraser_mode: str = "erased",  # "which_path", "erased", "no_marker"
    dephasing: float = 0.0,
) -> dict[str, float]:
    """Compute exact output probabilities for a Mach-Zehnder Quantum Eraser.

    Returns dict with keys:
      p_total_d1, p_total_d2,
      p_d1_r0, p_d2_r0, p_d1_r1, p_d2_r1,
      visibility
    """
    phi = np.deg2rad(phi_deg)
    g = float(np.clip(dephasing, 0.0, 1.0))
    vis = 1.0 - g

    if eraser_mode == "no_marker":
        p_d1 = 0.5 * (1.0 + vis * np.cos(phi))
        p_d2 = 0.5 * (1.0 - vis * np.cos(phi))
        return {
            "p_total_d1": float(p_d1),
            "p_total_d2": float(p_d2),
            "p_d1_r0": float(p_d1),
            "p_d2_r0": float(p_d2),
            "p_d1_r1": 0.0,
            "p_d2_r1": 0.0,
            "visibility": float(vis),
        }

    if eraser_mode == "which_path":
        # Marker measured in Z basis (|0>=upper, |1>=lower) -> destroys interference
        return {
            "p_total_d1": 0.5,
            "p_total_d2": 0.5,
            "p_d1_r0": 0.25,
            "p_d2_r0": 0.25,
            "p_d1_r1": 0.25,
            "p_d2_r1": 0.25,
            "visibility": 0.0,
        }

    # "erased": Marker measured in X basis (|+>=R0, |->=R1) -> fringes restored in subsets!
    p_d1_r0 = 0.25 * (1.0 + vis * np.cos(phi))
    p_d2_r0 = 0.25 * (1.0 - vis * np.cos(phi))
    p_d1_r1 = 0.25 * (1.0 - vis * np.cos(phi))
    p_d2_r1 = 0.25 * (1.0 + vis * np.cos(phi))
    return {
        "p_total_d1": float(p_d1_r0 + p_d1_r1),  # Still 0.5 overall (no FTL signaling!)
        "p_total_d2": float(p_d2_r0 + p_d2_r1),
        "p_d1_r0": float(p_d1_r0),
        "p_d2_r0": float(p_d2_r0),
        "p_d1_r1": float(p_d1_r1),
        "p_d2_r1": float(p_d2_r1),
        "visibility": float(vis),
    }


# ---------------------------------------------------------------------------
# Masa 4: 1D Quantum Walk & 2D Maze Quantum Wave Propagation
# ---------------------------------------------------------------------------

def simulate_1d_random_and_quantum_walk(
    steps: int,
    coin_type: str = "hadamard",  # "hadamard", "balanced", "asymmetric"
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return (positions, p_classical, p_quantum) after `steps` discrete steps."""
    n_steps = max(1, int(steps))
    size = 2 * n_steps + 1
    center = n_steps
    positions = np.arange(-n_steps, n_steps + 1, dtype=np.int32)

    # Classical symmetric random walk
    p_cl = np.zeros(size, dtype=np.float64)
    p_cl[center] = 1.0
    for _ in range(n_steps):
        nxt = np.zeros(size, dtype=np.float64)
        nxt[:-1] += 0.5 * p_cl[1:]
        nxt[1:] += 0.5 * p_cl[:-1]
        p_cl = nxt

    # Quantum coined walk: shape (2, size) for coin states (|L>=0, |R>=1)
    if coin_type == "balanced":
        # Symmetric Y-coin gives symmetric twin peaks from |0> initial coin
        coin = SQRT2_INV * np.array([[1.0, 1j], [1j, 1.0]], dtype=np.complex128)
        init_coin = np.array([1.0, 0.0], dtype=np.complex128)
    elif coin_type == "asymmetric":
        coin = hadamard()
        init_coin = np.array([1.0, 0.0], dtype=np.complex128)
    else:
        # Standard Hadamard with balanced initial state (|L> + i|R>)/sqrt(2)
        coin = hadamard()
        init_coin = SQRT2_INV * np.array([1.0, 1j], dtype=np.complex128)

    psi = np.zeros((2, size), dtype=np.complex128)
    psi[:, center] = init_coin

    for _ in range(n_steps):
        # Apply coin operator at every site
        psi = coin @ psi
        # Shift operator: |0> moves left, |1> moves right
        nxt = np.zeros_like(psi)
        nxt[0, :-1] = psi[0, 1:]
        nxt[1, 1:] = psi[1, :-1]
        psi = nxt

    p_q = np.abs(psi[0]) ** 2 + np.abs(psi[1]) ** 2
    p_q /= max(1e-15, p_q.sum())
    return positions, p_cl, p_q


def distribution_std(positions: np.ndarray, probs: np.ndarray) -> float:
    """Standard deviation of a discrete probability distribution."""
    mean = float(np.sum(positions * probs))
    var = float(np.sum(((positions - mean) ** 2) * probs))
    return float(np.sqrt(max(0.0, var)))


def step_2d_maze_waves(
    grid_walls: np.ndarray,
    classical_dist: np.ndarray,
    quantum_psi: np.ndarray,
    target_rc: tuple[int, int],
    mark_target: bool = True,
) -> tuple[np.ndarray, np.ndarray]:
    """Advance both classical diffusion and unitary-like quantum walk inside a 2D maze.

    `grid_walls` is a bool array (True = wall, False = open cell).
    `quantum_psi` is a complex128 array of the same shape (with optional oracle phase flip at target).
    """
    h, w = grid_walls.shape
    open_mask = ~grid_walls

    # Classical random walk step
    nxt_cl = np.zeros_like(classical_dist)
    for r in range(h):
        for c in range(w):
            if grid_walls[r, c] or classical_dist[r, c] <= 0.0:
                continue
            neighbors = []
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and open_mask[nr, nc]:
                    neighbors.append((nr, nc))
            if neighbors:
                share = classical_dist[r, c] / len(neighbors)
                for nr, nc in neighbors:
                    nxt_cl[nr, nc] += share
            else:
                nxt_cl[r, c] += classical_dist[r, c]

    # Quantum wave step: discrete-time phase-coherent diffusion with Grover oracle at target
    psi = quantum_psi.copy()
    if mark_target:
        tr, tc = target_rc
        if 0 <= tr < h and 0 <= tc < w and open_mask[tr, tc]:
            # Subtle phase kick that builds constructive interference at the goal
            psi[tr, tc] *= -1.0

    # Local neighbor scattering (simplified discrete Schrödinger wave propagation)
    nxt_q = np.zeros_like(psi)
    alpha = 0.45
    for r in range(h):
        for c in range(w):
            if grid_walls[r, c]:
                continue
            neighbors = []
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and open_mask[nr, nc]:
                    neighbors.append((nr, nc))
            if not neighbors:
                nxt_q[r, c] += psi[r, c]
                continue
            # Couple wave amplitude symmetrically with imaginary hopping phase
            in_sum = sum(psi[nr, nc] for nr, nc in neighbors) / len(neighbors)
            nxt_q[r, c] = (1.0 - alpha) * psi[r, c] + 1j * alpha * in_sum

    # Re-inject constructive amplification around marked target (Grover diffusion analog)
    if mark_target:
        tr, tc = target_rc
        mean_amp = np.mean(nxt_q[open_mask])
        nxt_q[open_mask] = 0.92 * nxt_q[open_mask] + 0.08 * (2.0 * mean_amp - nxt_q[open_mask])
        # Keep probability normalized
    norm = float(np.sqrt(np.sum(np.abs(nxt_q) ** 2)))
    if norm > 1e-15:
        nxt_q /= norm
    nxt_cl_sum = float(nxt_cl.sum())
    if nxt_cl_sum > 1e-15:
        nxt_cl /= nxt_cl_sum

    return nxt_cl, nxt_q

