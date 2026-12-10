"""Statistical analysis and visualization of poker simulations."""

import random
import time

from matplotlib.figure import Figure

from cards import Card
from simulation import simulate


WIN_COLOR = "#7BDBA5"
LOSS_COLOR = "#F38B89"
TIE_COLOR = "#E3C784"
RUNTIME_COLOR = "#8CC5E8"

FIGURE_COLOR = "#181F1B"
GRAPH_COLOR = "#173C2E"
TEXT_COLOR = "#F3F0E5"
GRID_COLOR = "#91AC9B"


def calculate_probabilities(results):
    """Convert simulation outcome counts into probabilities."""
    keys = ("wins", "losses", "ties")
    counts = [results[key] for key in keys]

    if any(type(count) is not int or count < 0 for count in counts):
        raise ValueError("Outcome counts must be nonnegative integers.")

    total = sum(counts)

    if total == 0:
        raise ValueError("At least one simulation outcome is required.")

    return {
        "win_probability": results["wins"] / total,
        "loss_probability": results["losses"] / total,
        "tie_probability": results["ties"] / total
    }


def validate_counts(counts, label):
    """Validate and return a sorted list of unique positive counts."""
    counts = list(counts)

    if not counts:
        raise ValueError(f"At least one {label} is required.")

    if any(type(count) is not int or count < 1 for count in counts):
        raise ValueError(f"Each {label} must be a positive integer.")

    if len(counts) != len(set(counts)):
        raise ValueError(f"Duplicate {label} values are not allowed.")

    return sorted(counts)


def compare_opponents(
    hero_cards,
    community_cards,
    opponent_counts,
    num_simulations,
    seed=None
):
    """Compare outcome probabilities across different opponent counts."""
    opponent_counts = validate_counts(
        opponent_counts, "opponent count"
    )

    data = []

    for opponents in opponent_counts:
        results = simulate(
            hero_cards,
            community_cards,
            opponents,
            num_simulations,
            seed=seed
        )

        data.append({
            "num_opponents": opponents,
            **calculate_probabilities(results)
        })

    return data


def analyze_convergence(
    hero_cards,
    community_cards,
    num_opponents,
    trial_counts,
    seed=None
):
    """Measure probability convergence and runtime across trial counts."""
    trial_counts = validate_counts(
        trial_counts, "simulation count"
    )

    if seed is None:
        seed = random.SystemRandom().getrandbits(64)

    data = []

    for trials in trial_counts:
        start_time = time.perf_counter()

        results = simulate(
            hero_cards,
            community_cards,
            num_opponents,
            trials,
            seed=seed
        )

        elapsed_time = time.perf_counter() - start_time

        data.append({
            "num_simulations": trials,
            "elapsed_time": elapsed_time,
            **calculate_probabilities(results)
        })

    return data


def create_axes(figure=None):
    """Create a graph using the poker table color theme."""
    if figure is None:
        figure = Figure(figsize=(8, 4.5))

    figure.clear()
    figure.set_facecolor(FIGURE_COLOR)

    ax = figure.add_subplot(111)
    ax.set_facecolor(GRAPH_COLOR)

    # Axis titles and numbers.
    ax.xaxis.label.set_color(TEXT_COLOR)
    ax.yaxis.label.set_color(TEXT_COLOR)
    ax.tick_params(axis="both", colors=TEXT_COLOR, labelsize=11)

    ax.xaxis.label.set_size(12)
    ax.yaxis.label.set_size(12)

    # Graph borders and gridlines.
    for spine in ax.spines.values():
        spine.set_color(GRID_COLOR)

    ax.grid(True, color=GRID_COLOR, alpha=0.2)
    ax.set_axisbelow(True)

    figure.set_layout_engine("constrained")

    return figure, ax

def style_probability_axes(ax):
    """Apply consistent formatting to probability graphs."""
    ax.set_ylabel("Probability (%)")
    ax.set_ylim(0, 100)
    ax.grid(True, alpha=0.25)
    ax.set_axisbelow(True)
    ax.legend(
        loc="best",
        frameon=False,
        labelcolor=TEXT_COLOR,
        fontsize=11
    )


def plot_opponent_comparison(data, figure=None):
    """Plot win, loss and tie probabilities by opponent count."""
    if not data:
        raise ValueError("Opponent comparison data cannot be empty.")

    opponents = [row["num_opponents"] for row in data]

    figure, ax = create_axes(figure)

    outcomes = (
        ("win_probability", "Win", WIN_COLOR, "o"),
        ("loss_probability", "Loss", LOSS_COLOR, "s"),
        ("tie_probability", "Tie", TIE_COLOR, "^")
    )

    for key, label, color, marker in outcomes:
        values = [row[key] * 100 for row in data]

        ax.plot(
            opponents,
            values,
            marker=marker,
            color=color,
            linewidth=2,
            label=label
        )

    ax.set_title(
        "How Opponents Affect Your Chances",
        color=TEXT_COLOR,
        fontsize=14,
        pad=12
    )

    ax.set_xlabel("Number of Opponents")
    ax.set_xticks(opponents)

    style_probability_axes(ax)

    return figure


def plot_convergence(data, figure=None):
    """Plot estimated win probability across simulation counts."""
    if not data:
        raise ValueError("Convergence data cannot be empty.")

    trials = [row["num_simulations"] for row in data]
    win = [row["win_probability"] * 100 for row in data]

    figure, ax = create_axes(figure)

    ax.plot(
        trials,
        win,
        marker="o",
        color=WIN_COLOR,
        linewidth=2,
        label="Estimated Win Probability"
    )

    ax.set_title(
        "Estimated Win Probability",
        color=TEXT_COLOR,
        fontsize=14,
        pad=12
    )

    ax.set_xlabel("Number of Simulations (Log Scale)")
    ax.set_xscale("log")
    ax.set_xticks(trials)
    ax.set_xticklabels([f"{count:,}" for count in trials])

    style_probability_axes(ax)

    return figure


def plot_runtime(data, figure=None):
    """Plot measured execution time against simulation count."""
    if not data:
        raise ValueError("Runtime data cannot be empty.")

    trials = [row["num_simulations"] for row in data]
    runtime = [row["elapsed_time"] for row in data]

    figure, ax = create_axes(figure)

    ax.plot(
        trials,
        runtime,
        marker="o",
        color=RUNTIME_COLOR,
        linewidth=2,
        label="Execution Time"
    )

    ax.set_title(
        "How Long Do Simulations Take?",
        color=TEXT_COLOR,
        fontsize=14,
        pad=12
    )
    ax.set_xlabel("Number of Simulations")
    ax.set_ylabel("Execution Time (seconds)")
    ax.set_ylim(bottom=0)
    ax.grid(True, alpha=0.25)
    ax.set_axisbelow(True)
    ax.legend(
        loc="best",
        frameon=False,
        labelcolor=TEXT_COLOR,
        fontsize=11
    )


    return figure


def main():
    """Run a standalone analysis demonstration using pocket aces."""
    import matplotlib.pyplot as plt

    hero_cards = [
        Card(14, "spades"),
        Card(14, "hearts")
    ]

    community_cards = []

    opponent_data = compare_opponents(
        hero_cards,
        community_cards,
        opponent_counts=[1, 2, 3, 4, 5, 6],
        num_simulations=5000,
        seed=42
    )

    convergence_data = analyze_convergence(
        hero_cards,
        community_cards,
        num_opponents=1,
        trial_counts=[100, 500, 1000, 5000, 10000],
        seed=42
    )

    print("\nOpponent Comparison")
    print("-" * 60)

    for row in opponent_data:
        print(
            f"Opponents: {row['num_opponents']} | "
            f"Win: {row['win_probability']:.2%} | "
            f"Loss: {row['loss_probability']:.2%} | "
            f"Tie: {row['tie_probability']:.2%}"
        )

    print("\nConvergence and Runtime Analysis")
    print("-" * 60)

    for row in convergence_data:
        print(
            f"Simulations: {row['num_simulations']:>6,} | "
            f"Win: {row['win_probability']:.2%} | "
            f"Time: {row['elapsed_time']:.4f} s"
        )

    plot_opponent_comparison(
        opponent_data, plt.figure(figsize=(8, 5))
    )

    plot_convergence(
        convergence_data, plt.figure(figsize=(8, 5))
    )

    plot_runtime(
        convergence_data, plt.figure(figsize=(8, 5))
    )

    plt.show()


if __name__ == "__main__":
    main()
