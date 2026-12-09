"""Unit tests for the Monte Carlo simulation engine."""

import unittest

from cards import Card
from simulation import simulate


class TestSimulation(unittest.TestCase):
    """Test simulation accuracy, reproducibility and input validation."""

    def setUp(self):
        """Prepare reusable player and community cards."""
        self.hero = [
            Card(14, "spades"),
            Card(14, "hearts")
        ]

        self.flop = [
            Card(10, "clubs"),
            Card(7, "diamonds"),
            Card(2, "hearts")
        ]

    def test_total_outcomes(self):
        """Check that outcome counts equal the number of trials."""
        results = simulate(self.hero, [], 2, 200, seed=42)

        self.assertEqual(sum(results.values()), 200)

    def test_result_keys(self):
        """Check that results contain wins, losses and ties."""
        results = simulate(self.hero, [], 1, 50, seed=42)

        self.assertEqual(
            set(results.keys()),
            {"wins", "losses", "ties"}
        )

    def test_nonnegative_results(self):
        """Check that outcome counts are nonnegative integers."""
        results = simulate(self.hero, [], 2, 100, seed=42)

        for value in results.values():
            self.assertIsInstance(value, int)
            self.assertGreaterEqual(value, 0)

    def test_reproducibility(self):
        """Check that identical seeds produce identical outcomes."""
        first = simulate(self.hero, [], 2, 100, seed=42)
        second = simulate(self.hero, [], 2, 100, seed=42)

        self.assertEqual(first, second)

    def test_guaranteed_win(self):
        """Check a hand that cannot lose or tie."""
        hero = [
            Card(14, "spades"),
            Card(13, "spades")
        ]

        board = [
            Card(12, "spades"),
            Card(11, "spades"),
            Card(10, "spades"),
            Card(2, "hearts"),
            Card(3, "clubs")
        ]

        results = simulate(hero, board, 3, 100, seed=42)

        self.assertEqual(
            results,
            {"wins": 100, "losses": 0, "ties": 0}
        )

    def test_guaranteed_tie(self):
        """Check a community board that guarantees a tie."""
        hero = [
            Card(2, "hearts"),
            Card(3, "clubs")
        ]

        board = [
            Card(rank, "spades")
            for rank in range(10, 15)
        ]

        results = simulate(hero, board, 3, 100, seed=42)

        self.assertEqual(
            results,
            {"wins": 0, "losses": 0, "ties": 100}
        )

    def test_guaranteed_loss(self):
        """Check a scenario in which the player must lose."""
        hero = [
            Card(2, "clubs"),
            Card(3, "diamonds")
        ]

        board = [
            Card(4, "hearts"),
            Card(5, "spades"),
            Card(7, "clubs"),
            Card(9, "diamonds"),
            Card(11, "hearts")
        ]

        results = simulate(hero, board, 22, 5, seed=42)

        self.assertEqual(
            results,
            {"wins": 0, "losses": 5, "ties": 0}
        )

    def test_valid_community_stages(self):
        """Check simulation support for every valid community stage."""
        turn = self.flop + [Card(8, "spades")]
        river = turn + [Card(6, "clubs")]

        for board in ([], self.flop, turn, river):
            with self.subTest(board_size=len(board)):
                results = simulate(
                    self.hero, board, 2, 50, seed=42
                )
                self.assertEqual(sum(results.values()), 50)

    def test_inputs_unchanged(self):
        """Check that simulations preserve the original card lists."""
        hero = self.hero.copy()
        board = self.flop.copy()

        simulate(hero, board, 2, 50, seed=42)

        self.assertEqual(hero, self.hero)
        self.assertEqual(board, self.flop)

    def test_invalid_hero_count(self):
        """Reject hands that do not contain exactly two cards."""
        with self.assertRaises(ValueError):
            simulate([self.hero[0]], [], 1, 100)

    def test_invalid_community_count(self):
        """Reject invalid numbers of community cards."""
        with self.assertRaises(ValueError):
            simulate(self.hero, self.flop[:1], 1, 100)

    def test_duplicate_cards(self):
        """Reject duplicate cards within the player hand."""
        hero = [
            Card(14, "spades"),
            Card(14, "spades")
        ]

        with self.assertRaises(ValueError):
            simulate(hero, [], 1, 100)

    def test_duplicate_community_card(self):
        """Reject cards shared between the player hand and board."""
        board = [
            Card(14, "spades"),
            Card(7, "clubs"),
            Card(3, "diamonds")
        ]

        with self.assertRaises(ValueError):
            simulate(self.hero, board, 1, 100)

    def test_invalid_card_type(self):
        """Reject inputs that are not Card objects."""
        with self.assertRaises(ValueError):
            simulate(["A", "K"], [], 1, 100)

    def test_zero_opponents(self):
        """Reject simulations without opponents."""
        with self.assertRaises(ValueError):
            simulate(self.hero, [], 0, 100)

    def test_too_many_opponents(self):
        """Reject opponent counts exceeding deck capacity."""
        with self.assertRaises(ValueError):
            simulate(self.hero, [], 23, 100)

    def test_invalid_simulation_count(self):
        """Reject nonpositive and noninteger simulation counts."""
        for count in (0, -100, 2.5):
            with self.subTest(count=count):
                with self.assertRaises(ValueError):
                    simulate(self.hero, [], 1, count)

    def test_invalid_opponent_type(self):
        """Reject noninteger opponent counts."""
        with self.assertRaises(ValueError):
            simulate(self.hero, [], 1.5, 100)


if __name__ == "__main__":
    unittest.main()
