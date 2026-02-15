#!/usr/bin/env python3
"""
Kinematic Bicycle Model - Random Rollout Trajectories

Simulates N random rollout trajectories using a kinematic bicycle model
with state [x, y, theta, v] and controls [steering_angle, acceleration].
"""

import numpy as np
import matplotlib.pyplot as plt


# ---------------------------------------------------------------------------
# Bicycle model
# ---------------------------------------------------------------------------

class BicycleModel:
    """Kinematic bicycle model.

    State:    [x, y, theta, v]
    Controls: [steering_angle, acceleration]

    Equations of motion:
        x_dot     = v * cos(theta)
        y_dot     = v * sin(theta)
        theta_dot = v * tan(steering_angle) / L
        v_dot     = acceleration
    """

    def __init__(self, wheelbase: float = 2.5):
        self.L = wheelbase  # distance between front and rear axles (metres)

    def step(self, state: np.ndarray, control: np.ndarray, dt: float) -> np.ndarray:
        """Euler-integrate the model by one timestep.

        Parameters
        ----------
        state : array [x, y, theta, v]
        control : array [steering_angle, acceleration]
        dt : float  integration timestep (seconds)

        Returns
        -------
        next_state : array [x, y, theta, v]
        """
        x, y, theta, v = state
        delta, a = control

        x_dot = v * np.cos(theta)
        y_dot = v * np.sin(theta)
        theta_dot = v * np.tan(delta) / self.L
        v_dot = a

        next_state = np.array([
            x + x_dot * dt,
            y + y_dot * dt,
            theta + theta_dot * dt,
            v + v_dot * dt,
        ])
        return next_state


# ---------------------------------------------------------------------------
# Random rollout
# ---------------------------------------------------------------------------

def random_rollout(
    model: BicycleModel,
    initial_state: np.ndarray,
    n_steps: int = 200,
    dt: float = 0.05,
    max_steering: float = 0.35,        # radians (~20 deg)
    accel_range: tuple = (-2.0, 3.0),  # m/s^2 (biased forward)
    v_range: tuple = (0.0, 20.0),      # m/s speed clamp
    smoothing: float = 0.85,           # temporal smoothing for controls
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Run a single rollout with smoothly-varying random controls.

    Controls are temporally correlated (low-pass filtered) so the
    vehicle follows smooth, realistic curves rather than jittering.
    """
    if rng is None:
        rng = np.random.default_rng()

    trajectory = np.zeros((n_steps + 1, 4))
    trajectory[0] = initial_state

    # smoothed control signals
    delta = 0.0
    accel = 1.0

    for t in range(n_steps):
        # blend previous control with a new random sample
        delta = smoothing * delta + (1 - smoothing) * rng.uniform(-max_steering, max_steering)
        accel = smoothing * accel + (1 - smoothing) * rng.uniform(*accel_range)

        control = np.array([delta, accel])
        next_state = model.step(trajectory[t], control, dt)
        # clamp speed
        next_state[3] = np.clip(next_state[3], *v_range)
        trajectory[t + 1] = next_state

    return trajectory


# ---------------------------------------------------------------------------
# Plotting
# ---------------------------------------------------------------------------

def plot_trajectories(
    trajectories: list[np.ndarray],
    save_path: str,
    arrow_interval: int = 25,
) -> None:
    """Plot all rollout trajectories on a 2D figure.

    Parameters
    ----------
    trajectories : list of ndarrays, each (n_steps+1, 4)
    save_path : path to save the figure
    arrow_interval : draw a heading arrow every this many steps
    """
    cmap = plt.colormaps["tab10"]
    n_traj = len(trajectories)

    fig, ax = plt.subplots(figsize=(10, 8))

    for i, traj in enumerate(trajectories):
        colour = cmap(i % 10)
        xs, ys, thetas = traj[:, 0], traj[:, 1], traj[:, 2]

        # trajectory line
        ax.plot(xs, ys, color=colour, linewidth=1.2, alpha=0.8,
                label=f"Rollout {i + 1}")

        # end point
        ax.plot(xs[-1], ys[-1], marker="s", color=colour,
                markersize=6, markeredgecolor="black", markeredgewidth=0.5)

        # heading arrows at regular intervals
        arrow_len = 0.8
        for k in range(0, len(xs), arrow_interval):
            dx = arrow_len * np.cos(thetas[k])
            dy = arrow_len * np.sin(thetas[k])
            ax.annotate(
                "",
                xy=(xs[k] + dx, ys[k] + dy),
                xytext=(xs[k], ys[k]),
                arrowprops=dict(arrowstyle="->", color=colour, lw=1.5),
            )

    # start point (same for all trajectories)
    ax.plot(0, 0, marker="o", color="black", markersize=10, zorder=5,
            label="Start")

    ax.set_xlabel("x  [m]", fontsize=12)
    ax.set_ylabel("y  [m]", fontsize=12)
    ax.set_title("Bicycle Model - Random Rollout Trajectories", fontsize=14)
    ax.legend(loc="best", fontsize=8, ncol=2)
    ax.set_aspect("equal")
    ax.grid(True, linestyle="--", alpha=0.4)
    fig.tight_layout()
    fig.savefig(save_path, dpi=150)
    plt.close(fig)
    print(f"Figure saved to {save_path}")


# ---------------------------------------------------------------------------
# Summary statistics
# ---------------------------------------------------------------------------

def print_summary(trajectories: list[np.ndarray], dt: float) -> None:
    """Print summary statistics for all trajectories."""
    print("\n" + "=" * 60)
    print("  Summary Statistics")
    print("=" * 60)

    final_distances = []
    arc_lengths = []

    for i, traj in enumerate(trajectories):
        # Euclidean distance from origin at final step
        final_dist = np.hypot(traj[-1, 0], traj[-1, 1])
        final_distances.append(final_dist)

        # Arc length (total path length)
        diffs = np.diff(traj[:, :2], axis=0)
        seg_lengths = np.hypot(diffs[:, 0], diffs[:, 1])
        arc_len = np.sum(seg_lengths)
        arc_lengths.append(arc_len)

        print(f"  Rollout {i + 1:>2d}:  final dist = {final_dist:7.2f} m,  "
              f"path length = {arc_len:7.2f} m")

    print("-" * 60)
    print(f"  Final distance from origin  "
          f"min = {min(final_distances):7.2f} m,  "
          f"max = {max(final_distances):7.2f} m")
    print(f"  Trajectory arc length       "
          f"min = {min(arc_lengths):7.2f} m,  "
          f"max = {max(arc_lengths):7.2f} m")
    print(f"  Simulation time per rollout: "
          f"{(len(trajectories[0]) - 1) * dt:.1f} s  "
          f"({len(trajectories[0]) - 1} steps, dt={dt})")
    print("=" * 60 + "\n")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main(
    n_rollouts: int = 10,
    n_steps: int = 200,
    dt: float = 0.05,
    seed: int = 42,
) -> None:
    rng = np.random.default_rng(seed)
    model = BicycleModel(wheelbase=2.5)
    initial_state = np.array([0.0, 0.0, 0.0, 5.0])  # origin, heading east, 5 m/s

    trajectories = []
    for _ in range(n_rollouts):
        traj = random_rollout(model, initial_state, n_steps=n_steps, dt=dt, rng=rng)
        trajectories.append(traj)

    save_path = "/home/jiong/Desktop/VisalAutoRacing/trajectory_rollouts.png"
    plot_trajectories(trajectories, save_path=save_path)
    print_summary(trajectories, dt=dt)


if __name__ == "__main__":
    main()
