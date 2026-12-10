# Texas Hold'em Poker Probability Simulator

### Monte Carlo Simulation and Statistical Analysis

**Developed by Arun Tailor and Anar Nuruzada**

Software Carpentry — Final Project

December 2026

## Project Overview

Texas Hold'em is a game in which decisions are made with incomplete information. While players know their own cards and any revealed community cards, the remaining cards and opponents' hands are unknown. This makes poker an interesting application of probability, statistics, and computational modeling.

Our project uses Monte Carlo simulation to estimate the likelihood of winning, losing, or tying a Texas Hold'em hand under different game conditions. We developed an interactive Python application that allows users to select their cards, specify the number of opponents, and explore how different simulation settings influence the estimated probabilities.

Beyond calculating individual hand probabilities, the application examines how the number of opponents affects the likelihood of winning, how probability estimates converge as the number of simulations increases, and how computational runtime scales with simulation size.

The goal of this project is to demonstrate the practical application of statistical simulation, algorithm development, object-oriented programming, data visualization, and software testing within a single interactive application.

## Features

The application is organized into three main tabs.

### Poker Odds

The Poker Odds tab provides an interactive poker table where users can select two player cards and up to five community cards from a standard 52-card deck.

Users can specify the number of opponents and simulation trials before running the Monte Carlo simulation. The results are displayed as win, loss, and tie percentages, accompanied by a colored probability bar and a summary of the simulated outcomes.

The interface prevents duplicate card selection and validates inputs before performing calculations.

### Compare Opponents

This tab allows users to investigate how the number of opponents affects the probability of winning a particular hand.

The selected player and community cards remain constant while the number of opponents varies. The resulting win, loss, and tie probabilities are plotted together, allowing users to visualize how the same hand performs under different scenarios.

### Simulation Size & Speed

This tab explores the relationship between simulation size, probability estimates, and computational performance.

The application evaluates five simulation sizes: 100, 500, 1,000, 5,000, and 10,000 trials. Two graphs are generated:

- Probability convergence, which illustrates how the estimated win probability changes as additional trials are performed.
- Computational runtime, which measures the execution time required for each simulation size.

These analyses demonstrate the trade-off between computational cost and statistical precision.

## Installation and Setup

### Requirements

The application requires Python with Tkinter support and the following external libraries:

- Pillow — image loading and processing.
- Matplotlib — statistical graph generation and visualization.

The application was tested locally on macOS using Python 3.14.5.

### Clone the Repository

From a terminal, run:

    git clone https://github.com/anuruzada/PokerProbabilitySimulator_AN_AT.git
    cd PokerProbabilitySimulator_AN_AT

### Create a Virtual Environment

Creating a virtual environment is recommended to keep the project's dependencies separate from other Python applications.

    python3 -m venv .venv

Activate the environment on macOS or Linux:

    source .venv/bin/activate

On Windows:

    .venv\Scripts\activate

Install the required dependencies:

    python -m pip install -r requirements.txt

To verify that Tkinter is available, run:

    python -m tkinter

A small demonstration window should appear. If Tkinter is unavailable, install the appropriate Tk support for your Python installation.

### Run the Application

From the project directory, launch the simulator using:

    python main.py

The application can also be launched by running `main.py` through an IDE such as PyCharm.

## Using the Simulator

1. Open the Poker Odds tab.
2. Click the two player card slots and select the desired cards.
3. Select any known community cards in the order they are revealed.
4. Enter the number of opponents and the desired number of simulations.
5. Click Run Simulation to calculate the outcome probabilities.
6. Navigate to Compare Opponents to examine the effect of different opponent counts.
7. Navigate to Simulation Size & Speed to investigate probability convergence and execution time.

The simulator supports all four stages of a Texas Hold'em hand:

| Game Stage | Known Community Cards |
|---|---:|
| Pre-flop | 0 |
| Flop | 3 |
| Turn | 4 |
| River | 5 |

The Reset button restores the interface to its initial state.

## Computational Methodology

### Card and Deck Representation

A standard playing card is represented by a numerical rank and suit. Ranks range from 2 through 14, with 11 representing Jack, 12 representing Queen, 13 representing King, and 14 representing Ace.

The Deck class constructs all 52 unique combinations of ranks and suits and provides methods for shuffling, dealing, and removing cards.

### Poker Hand Evaluation

Texas Hold'em requires players to construct their strongest possible five-card hand from their two personal cards and five community cards.

The hand evaluation algorithm examines every possible five-card combination from the available cards and assigns each combination a numerical score based on its hand category and tie-breaking values.

The supported hand categories, from strongest to weakest, are:

1. Straight flush, including royal flush
2. Four of a kind
3. Full house
4. Flush
5. Straight
6. Three of a kind
7. Two pair
8. One pair
9. High card

Hand scores are represented as tuples, allowing Python to compare hand categories, card ranks, and kickers directly. The evaluator also accounts for ace-low straights and hands of equal strength.

### Monte Carlo Simulation

Enumerating every possible combination of unknown cards can become computationally expensive, particularly when several opponents are involved. Monte Carlo simulation provides an alternative by repeatedly sampling possible outcomes.

The available deck is constructed once by removing the known cards. Each trial then follows the sampling and evaluation procedure below:

1. Randomly sample the remaining community cards and opponents' cards without replacement.
2. Evaluate the strongest five-card hand for the player and each opponent.
3. Compare the player's score with the strongest opposing score.
4. Record the outcome as a win, loss, or tie.

This process is repeated for the specified number of trials. The remaining deck is sampled independently for each trial.

The estimated probabilities are calculated as follows:

    P(Win)  = Number of Wins / Total Simulations
    P(Loss) = Number of Losses / Total Simulations
    P(Tie)  = Number of Ties / Total Simulations

The three probabilities sum to one, apart from possible rounding in their displayed percentages.

A tie is recorded when the player's hand equals the strongest opposing hand. If any opponent has a stronger hand, the outcome is recorded as a loss.

## Statistical Analysis

### Opponent Comparison

The opponent comparison analysis evaluates the same player hand and community cards across multiple opponent counts while maintaining a consistent number of simulation trials per scenario.

Increasing the number of opponents generally decreases the likelihood of an outright win because there are more opportunities for an opposing player to obtain a stronger hand.

### Simulation Convergence

Monte Carlo probability estimates are subject to random sampling variation. Smaller simulation sizes may produce noticeably different estimates, while larger samples generally provide greater statistical precision.

The convergence analysis uses the same random seed across increasing simulation sizes so that the underlying random sequences remain consistent. This allows us to examine how probability estimates change as additional trials are included.

The estimated standard error of a win probability is approximately:

    SE = sqrt(p × (1 − p) / N)

where `p` is the estimated win probability and `N` is the number of simulations.

Increasing the number of trials generally reduces sampling uncertainty, although individual estimates are not guaranteed to improve monotonically.

### Computational Runtime

Execution time is measured using Python's `time.perf_counter()` function.

Each simulation size is timed separately, allowing the application to investigate how runtime changes as the number of trials increases.

For a fixed number of opponents, computational runtime is expected to scale approximately linearly with the number of simulations. Increasing the number of opponents also increases the number of hands that must be evaluated during each trial.

## Example Results

One example investigated during development was a pair of aces before the flop, with 5,000 simulations performed for each opponent count using a fixed random seed.

| Opponents | Win Probability | Loss Probability | Tie Probability |
|---:|---:|---:|---:|
| 1 | 84.50% | 14.90% | 0.60% |
| 2 | 72.50% | 26.78% | 0.72% |
| 3 | 63.56% | 35.88% | 0.56% |
| 4 | 54.60% | 44.76% | 0.64% |
| 5 | 48.14% | 51.26% | 0.60% |
| 6 | 42.14% | 57.08% | 0.78% |

Although pocket aces represent a strong starting hand, the results demonstrate how substantially the probability of winning decreases as more opponents participate.

A separate convergence experiment was conducted using the same starting hand against one opponent.

| Simulations | Estimated Win Probability | Execution Time |
|---:|---:|---:|
| 100 | 85.00% | 0.0189 s |
| 500 | 81.20% | 0.0902 s |
| 1,000 | 81.40% | 0.1837 s |
| 5,000 | 84.50% | 0.9222 s |
| 10,000 | 84.92% | 1.7955 s |

The results illustrate the fluctuations associated with Monte Carlo sampling and the approximately linear relationship between simulation size and execution time.

These values represent actual development runs. Probability estimates may vary between runs, and execution times depend on the computer and simulation settings.

## Project Structure

    PokerProbabilitySimulator_AN_AT/
    ├── main.py
    ├── gui.py
    ├── table_view.py
    ├── cards.py
    ├── hand_evaluator.py
    ├── simulation.py
    ├── analysis.py
    ├── requirements.txt
    ├── README.md
    ├── assets/
    │   ├── cards/
    │   ├── table/
    │   ├── generate_assets.py
    │   └── README.md
    └── tests/
        ├── test_cards.py
        ├── test_hands.py
        ├── test_simulation.py
        └── test_analysis.py

| File | Description |
|---|---|
| `main.py` | Application entry point |
| `gui.py` | Graphical interface, simulation controls, background processing, and statistical graph integration |
| `table_view.py` | Interactive poker table and card selection |
| `cards.py` | Card and Deck classes |
| `hand_evaluator.py` | Poker hand classification, scoring, and comparison |
| `simulation.py` | Monte Carlo simulation engine and input validation |
| `analysis.py` | Probability calculations, statistical analysis, and graph generation |
| `requirements.txt` | External Python dependencies |
| `assets/` | Playing card artwork, table background, and asset documentation |
| `tests/` | Automated unit tests |

The application separates its computational logic from the graphical interface so that the simulation and statistical analysis functions can also be used independently.

To run the standalone statistical analysis demonstration:

    python analysis.py

## Visual Assets

The graphical interface incorporates a custom collection of 55 PNG images, including all 52 playing cards, a card back, an empty card selection slot, and a textured poker table background.

The artwork was developed programmatically using Python and Pillow to maintain consistent dimensions, colors, suit symbols, and visual styling.

Card images follow the `{rank}_{suit}.png` naming convention, which corresponds directly to the Card class.

Further information about asset generation, dimensions, validation, and attribution is available in [assets/README.md](assets/README.md).

## Testing and Validation

Automated testing was incorporated throughout development to verify the mathematical accuracy, reliability, and consistency of the application.

The test suite uses Python's built-in `unittest` framework.

| Test Module | Number of Tests |
|---|---:|
| Card and Deck functionality | 13 |
| Poker hand evaluation | 21 |
| Monte Carlo simulation | 18 |
| Statistical analysis | 20 |
| **Total** | **72** |

The tests cover card creation, deck integrity, hand rankings, tie-breaking, duplicate card detection, input validation, reproducibility, guaranteed outcomes, probability calculations, and statistical graph generation.

To run the complete test suite:

    python -B -m unittest discover -s tests -v

To validate the visual assets:

    python -B -c "from assets.generate_assets import validate_assets; validate_assets()"

During final validation on December 10, 2026, all 72 unit tests passed in 0.562 seconds, all 55 visual assets passed validation, and no dependency conflicts were reported.

The graphical interface was also exercised manually to verify card selection, probability calculations, and statistical graph rendering. Code-quality checks were conducted using Ruff to identify formatting and documentation issues.

## Assumptions and Limitations

The simulator is designed as an educational statistical modeling tool rather than a complete poker game.

The model assumes that opponents' unknown cards are randomly distributed among the remaining cards in the deck. It does not account for betting behavior, opponent-specific strategies, bluffing, player position, or the likelihood of opponents folding particular hands.

Win probabilities represent the likelihood of an outright win at showdown. Ties are reported separately rather than being converted into fractional pot equity.

Monte Carlo results are estimates rather than exact probabilities. Increasing the number of trials generally improves statistical precision but also increases computational cost.

## Team Contributions

### Arun Tailor

- Development of the Monte Carlo simulation engine and simulation unit tests.
- Creation, generation, and validation of the playing card and poker table visual assets.
- Development of opponent comparison, probability convergence, and computational runtime analysis.
- Implementation of statistical graphs and analysis unit tests.
- Integration of the statistical analysis features into the graphical interface.
- Dependency management, code documentation, and regression testing.

### Anar Nuruzada

- Development of the Card and Deck classes.
- Implementation of the poker hand evaluation and scoring algorithms.
- Development of card and hand evaluation unit tests.
- Development of the initial graphical interface and simulation integration.
- Implementation of the interactive poker table and card selection system.
- Improvements to interface layout, graph styling, result interpretation, and input handling.

Both team members contributed to integration, testing, debugging, and the overall development of the application.

## Tools and Acknowledgments

This project was developed using Python, Tkinter, Pillow, Matplotlib, Git, and GitHub.

- [Python Documentation](https://docs.python.org/3/)
- [Tkinter Documentation](https://docs.python.org/3/library/tkinter.html)
- [Pillow Documentation](https://pillow.readthedocs.io/)
- [Matplotlib Documentation](https://matplotlib.org/stable/)

AI-assisted development tools were used during portions of the project for programming assistance, debugging, documentation, and procedural visual asset development.

## Conclusion

This project demonstrates how computational simulation can be used to investigate probability in situations involving incomplete information.

By combining a Monte Carlo simulation engine with an interactive graphical interface and statistical visualization, we developed an application that allows users to explore both the probability of poker outcomes and the computational behavior of the underlying simulation.

The project brings together object-oriented programming, algorithm development, statistical analysis, visualization, software testing, and collaborative version control into a practical application of the concepts introduced throughout Software Carpentry.
