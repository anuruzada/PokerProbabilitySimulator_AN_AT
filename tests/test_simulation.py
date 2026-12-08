import unittest

from cards import Card
from simulation import simulate


class TestSimulation(unittest.TestCase):

    def setUp(self):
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
        results = simulate(self.hero, [], 2, 200, seed=42)

        self.assertEqual(sum(results.values()), 200)

    def test_result_keys(self):
        results = simulate(self.hero, [], 1, 50, seed=42)

        self.assertEqual(
            set(results.keys()),
            {"wins", "losses", "ties"}
        )

    def test_nonnegative_results(self):
        results = simulate(self.hero, [], 2, 100, seed=42)

        for value in results.values():
            self.assertIsInstance(value, int)
            self.assertGreaterEqual(value, 0)

    def test_reproducibility(self):
        first = simulate(self.hero, [], 2, 100, seed=42)
        second = simulate(self.hero, [], 2, 100, seed=42)

        self.assertEqual(first, second)

    def test_guaranteed_win(self):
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
        turn = self.flop + [Card(8, "spades")]
        river = turn + [Card(6, "clubs")]

        for board in ([], self.flop, turn, river):
            with self.subTest(board_size=len(board)):
                results = simulate(
                    self.hero, board, 2, 50, seed=42
                )
                self.assertEqual(sum(results.values()), 50)

    def test_inputs_unchanged(self):
        hero = self.hero.copy()
        board = self.flop.copy()

        simulate(hero, board, 2, 50, seed=42)

        self.assertEqual(hero, self.hero)
        self.assertEqual(board, self.flop)

    def test_invalid_hero_count(self):
        with self.assertRaises(ValueError):
            simulate([self.hero[0]], [], 1, 100)

    def test_invalid_community_count(self):
        with self.assertRaises(ValueError):
            simulate(self.hero, self.flop[:1], 1, 100)

    def test_duplicate_cards(self):
        hero = [
            Card(14, "spades"),
            Card(14, "spades")
        ]

        with self.assertRaises(ValueError):
            simulate(hero, [], 1, 100)

    def test_duplicate_community_card(self):
        board = [
            Card(14, "spades"),
            Card(7, "clubs"),
            Card(3, "diamonds")
        ]

        with self.assertRaises(ValueError):
            simulate(self.hero, board, 1, 100)

    def test_invalid_card_type(self):
        with self.assertRaises(ValueError):
            simulate(["A", "K"], [], 1, 100)

    def test_zero_opponents(self):
        with self.assertRaises(ValueError):
            simulate(self.hero, [], 0, 100)

    def test_too_many_opponents(self):
        with self.assertRaises(ValueError):
            simulate(self.hero, [], 23, 100)

    def test_invalid_simulation_count(self):
        for count in (0, -100, 2.5):
            with self.subTest(count=count):
                with self.assertRaises(ValueError):
                    simulate(self.hero, [], 1, count)

    def test_invalid_opponent_type(self):
        with self.assertRaises(ValueError):
            simulate(self.hero, [], 1.5, 100)


if __name__ == "__main__":
    unittest.main()