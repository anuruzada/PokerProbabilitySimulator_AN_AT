"""Unit tests for statistical analysis and visualization."""

import unittest

from matplotlib.figure import Figure

from analysis import (
    analyze_convergence,
    calculate_probabilities,
    compare_opponents,
    plot_convergence,
    plot_opponent_comparison,
    plot_runtime
)
from cards import Card


class TestAnalysis(unittest.TestCase):
    """Test statistical calculations and analysis graphs."""

    def setUp(self):
        """Create reusable cards for analysis tests."""
        self.hero = [
            Card(14, "spades"),
            Card(14, "hearts")
        ]

        self.community = []

    def test_calculate_probabilities(self):
        """Check conversion from outcome counts to probabilities."""
        results = {
            "wins": 70,
            "losses": 25,
            "ties": 5
        }

        probabilities = calculate_probabilities(results)

        self.assertAlmostEqual(
            probabilities["win_probability"], 0.70
        )
        self.assertAlmostEqual(
            probabilities["loss_probability"], 0.25
        )
        self.assertAlmostEqual(
            probabilities["tie_probability"], 0.05
        )

    def test_probability_sum(self):
        """Check that all outcome probabilities sum to one."""
        probabilities = calculate_probabilities({
            "wins": 32,
            "losses": 63,
            "ties": 5
        })

        self.assertAlmostEqual(sum(probabilities.values()), 1.0)

    def test_zero_outcomes(self):
        """Reject an empty set of simulation outcomes."""
        with self.assertRaises(ValueError):
            calculate_probabilities({
                "wins": 0,
                "losses": 0,
                "ties": 0
            })

    def test_negative_outcomes(self):
        """Reject negative simulation outcome counts."""
        with self.assertRaises(ValueError):
            calculate_probabilities({
                "wins": -1,
                "losses": 5,
                "ties": 0
            })

    def test_invalid_outcome_type(self):
        """Reject noninteger simulation outcome counts."""
        with self.assertRaises(ValueError):
            calculate_probabilities({
                "wins": 2.5,
                "losses": 5,
                "ties": 0
            })

    def test_opponent_comparison(self):
        """Check the result structure for multiple opponents."""
        data = compare_opponents(
            self.hero,
            self.community,
            [1, 2, 3],
            50,
            seed=42
        )

        self.assertEqual(len(data), 3)

        for row, opponents in zip(data, [1, 2, 3]):
            self.assertEqual(row["num_opponents"], opponents)

            total = (
                row["win_probability"]
                + row["loss_probability"]
                + row["tie_probability"]
            )

            self.assertAlmostEqual(total, 1.0)

    def test_opponent_reproducibility(self):
        """Check that a fixed seed reproduces comparison results."""
        first = compare_opponents(
            self.hero, self.community, [1, 2], 50, seed=42
        )

        second = compare_opponents(
            self.hero, self.community, [1, 2], 50, seed=42
        )

        self.assertEqual(first, second)

    def test_empty_opponent_counts(self):
        """Reject an empty opponent comparison."""
        with self.assertRaises(ValueError):
            compare_opponents(
                self.hero, self.community, [], 50
            )

    def test_invalid_opponent_count(self):
        """Reject a scenario with zero opponents."""
        with self.assertRaises(ValueError):
            compare_opponents(
                self.hero, self.community, [0], 50
            )

    def test_duplicate_opponent_counts(self):
        """Reject repeated opponent counts."""
        with self.assertRaises(ValueError):
            compare_opponents(
                self.hero, self.community, [1, 1], 50
            )

    def test_convergence_results(self):
        """Check convergence results and recorded execution times."""
        data = analyze_convergence(
            self.hero,
            self.community,
            1,
            [20, 50, 100],
            seed=42
        )

        self.assertEqual(len(data), 3)

        for row, trials in zip(data, [20, 50, 100]):
            self.assertEqual(row["num_simulations"], trials)
            self.assertGreaterEqual(row["elapsed_time"], 0)

            total = (
                row["win_probability"]
                + row["loss_probability"]
                + row["tie_probability"]
            )

            self.assertAlmostEqual(total, 1.0)

    def test_convergence_sorting(self):
        """Check that trial counts are returned in ascending order."""
        data = analyze_convergence(
            self.hero,
            self.community,
            1,
            [100, 20, 50],
            seed=42
        )

        counts = [row["num_simulations"] for row in data]

        self.assertEqual(counts, [20, 50, 100])

    def test_convergence_reproducibility(self):
        """Check reproducible probabilities independently of runtime."""
        first = analyze_convergence(
            self.hero, self.community, 1, [20, 50], seed=42
        )

        second = analyze_convergence(
            self.hero, self.community, 1, [20, 50], seed=42
        )

        keys = (
            "win_probability",
            "loss_probability",
            "tie_probability"
        )

        for first_row, second_row in zip(first, second):
            for key in keys:
                self.assertEqual(first_row[key], second_row[key])

    def test_invalid_trial_counts(self):
        """Reject nonpositive and empty simulation counts."""
        for counts in ([0], [-10], [], [2.5], [True], [10, 10]):
            with self.subTest(counts=counts):
                with self.assertRaises(ValueError):
                    analyze_convergence(
                        self.hero, self.community, 1, counts
                    )

    def test_guaranteed_tie(self):
        """Check a scenario where the board guarantees a tie."""
        hero = [
            Card(2, "hearts"),
            Card(3, "clubs")
        ]

        community = [
            Card(10, "spades"),
            Card(11, "spades"),
            Card(12, "spades"),
            Card(13, "spades"),
            Card(14, "spades")
        ]

        data = compare_opponents(
            hero, community, [1, 2, 3], 20, seed=42
        )

        for row in data:
            self.assertEqual(row["win_probability"], 0)
            self.assertEqual(row["loss_probability"], 0)
            self.assertEqual(row["tie_probability"], 1)

    def test_opponent_comparison_plot(self):
        """Check that comparison plots contain three outcome lines."""
        data = compare_opponents(
            self.hero, self.community, [1, 2], 20, seed=42
        )

        figure = plot_opponent_comparison(data)

        self.assertIsInstance(figure, Figure)
        self.assertEqual(len(figure.axes), 1)
        self.assertEqual(len(figure.axes[0].lines), 3)

    def test_convergence_plot(self):
        """Check that convergence plots use a logarithmic axis."""
        data = analyze_convergence(
            self.hero, self.community, 1, [20, 50], seed=42
        )

        figure = plot_convergence(data)

        self.assertIsInstance(figure, Figure)
        self.assertEqual(len(figure.axes), 1)
        self.assertEqual(figure.axes[0].get_xscale(), "log")

    def test_runtime_plot(self):
        """Check that runtime plots contain measured execution times."""
        data = analyze_convergence(
            self.hero, self.community, 1, [20, 50], seed=42
        )

        figure = plot_runtime(data)

        self.assertIsInstance(figure, Figure)

        values = list(figure.axes[0].lines[0].get_ydata())
        expected = [row["elapsed_time"] for row in data]

        self.assertEqual(values, expected)

    def test_reuse_figure(self):
        """Check that a supplied figure can be reused."""
        data = compare_opponents(
            self.hero, self.community, [1, 2], 20, seed=42
        )

        figure = Figure()

        returned = plot_opponent_comparison(data, figure)

        self.assertIs(returned, figure)
        self.assertEqual(len(figure.axes), 1)

    def test_empty_plot_data(self):
        """Reject empty data for each graph type."""
        functions = (
            plot_opponent_comparison,
            plot_convergence,
            plot_runtime
        )

        for function in functions:
            with self.subTest(function=function.__name__):
                with self.assertRaises(ValueError):
                    function([])


if __name__ == "__main__":
    unittest.main()
