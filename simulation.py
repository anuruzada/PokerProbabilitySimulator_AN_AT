"""Monte Carlo simulation of Texas Hold'em poker outcomes."""

import random

from cards import Card, Deck
from hand_evaluator import evaluate_hand


def validate_inputs(hero_cards, community_cards,
                    num_opponents, num_simulations):
    """Validate cards, opponent counts and simulation settings."""
    if len(hero_cards) != 2:
        raise ValueError("Exactly two player cards are required.")

    if len(community_cards) not in (0, 3, 4, 5):
        raise ValueError("Select 0, 3, 4, or 5 community cards.")

    known_cards = list(hero_cards) + list(community_cards)

    if not all(isinstance(card, Card) for card in known_cards):
        raise ValueError("All cards must be Card objects.")

    card_values = [(card.rank, card.suit) for card in known_cards]

    if len(card_values) != len(set(card_values)):
        raise ValueError("Duplicate cards are not allowed.")

    if type(num_opponents) is not int or num_opponents < 1:
        raise ValueError("The number of opponents must be a positive integer.")

    if type(num_simulations) is not int or num_simulations < 1:
        raise ValueError("The number of simulations must be a positive integer.")

    remaining_cards = 52 - len(known_cards)
    required_cards = 5 - len(community_cards) + 2 * num_opponents

    if required_cards > remaining_cards:
        raise ValueError("Not enough cards for the selected opponents.")


def simulate(hero_cards, community_cards, num_opponents,
             num_simulations, seed=None):
    """Estimate win, loss and tie frequencies through random trials."""
    validate_inputs(
        hero_cards,
        community_cards,
        num_opponents,
        num_simulations
    )

    hero_cards = list(hero_cards)
    community_cards = list(community_cards)

    rng = random.Random(seed)

    deck = Deck()

    for card in hero_cards + community_cards:
        deck.remove_card(card)

    available_cards = list(deck.cards)

    missing_community = 5 - len(community_cards)
    required_cards = missing_community + 2 * num_opponents

    results = {
        "wins": 0,
        "losses": 0,
        "ties": 0
    }

    for _ in range(num_simulations):

        sampled_cards = rng.sample(
            available_cards,
            required_cards
        )

        board = community_cards + sampled_cards[:missing_community]

        hero_score = evaluate_hand(hero_cards + board)

        opponent_scores = []

        for opponent in range(num_opponents):

            start = missing_community + opponent * 2

            opponent_cards = sampled_cards[start:start + 2]

            opponent_score = evaluate_hand(
                opponent_cards + board
            )

            opponent_scores.append(opponent_score)

        best_opponent_score = max(opponent_scores)

        if hero_score > best_opponent_score:
            results["wins"] += 1

        elif hero_score < best_opponent_score:
            results["losses"] += 1

        else:
            results["ties"] += 1

    return results
