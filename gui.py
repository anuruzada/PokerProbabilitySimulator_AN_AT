"""Graphical interface for the poker probability simulator."""

import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from analysis import (
    analyze_convergence,
    calculate_probabilities,
    compare_opponents,
    plot_convergence,
    plot_opponent_comparison,
    plot_runtime,
    validate_counts
)
from cards import Card
from simulation import simulate
from table_view import PokerTable, SYMBOLS


RANKS = (
    "2", "3", "4", "5", "6", "7", "8", "9",
    "10", "J", "Q", "K", "A"
)

SUITS = ("hearts", "diamonds", "clubs", "spades")


class PokerGUI:
    """Display the poker simulator and statistical analysis tools."""

    def __init__(self, root):
        """Initialize application settings and interface components."""
        self.root = root
        self.root.title("Texas Hold'em Poker Probability Simulator")
        self.root.geometry("820x720")
        self.root.minsize(700, 540)

        self.opponents = tk.StringVar(value="3")
        self.simulations = tk.StringVar(value="1000")

        self.win_result = tk.StringVar(value="–")
        self.loss_result = tk.StringVar(value="–")
        self.tie_result = tk.StringVar(value="–")

        self.status = tk.StringVar(value="Ready")
        self.card_summary = tk.StringVar()

        self.scenario_max = tk.StringVar(value="6")
        self.scenario_trials = tk.StringVar(value="1000")
        self.scenario_status = tk.StringVar(value="Ready")

        self.trial_counts = [100, 500, 1000, 5000, 10000]
        self.convergence_status = tk.StringVar(value="Ready")
        self.scenario_explanation = tk.StringVar()
        self.convergence_explanation = tk.StringVar()

        self.action_buttons = []
        self.job_queue = queue.Queue()
        self.busy = False

        self.create_widgets()

        # Detect changes to selected cards.
        for rank, suit in self.player_cards + self.community_cards:

            rank.trace_add(
                "write",
                lambda *args: self.invalidate_results(
                    "hand", "scenario", "convergence"
                )
            )

            suit.trace_add(
                "write",
                lambda *args: self.invalidate_results(
                    "hand", "scenario", "convergence"
                )
            )

        # Detect changes to simulation settings.
        self.opponents.trace_add(
            "write",
            lambda *args: self.invalidate_results(
                "hand", "convergence"
            )
        )

        self.simulations.trace_add(
            "write",
            lambda *args: self.invalidate_results("hand")
        )

        self.scenario_max.trace_add(
            "write",
            lambda *args: self.invalidate_results("scenario")
        )

        self.scenario_trials.trace_add(
            "write",
            lambda *args: self.invalidate_results("scenario")
        )


    def create_widgets(self):
        """Create the application header and three analysis tabs."""
        main = ttk.Frame(self.root, padding=15)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main,
            text="Texas Hold'em Probability Simulator",
            font=("Arial", 22, "bold")
        ).pack(pady=(0, 5))

        ttk.Label(
            main,
            text="Monte Carlo Simulation and Statistical Analysis",
            font=("Arial", 13)
        ).pack(pady=(0, 12))

        self.notebook = ttk.Notebook(main)
        self.notebook.pack(fill="both", expand=True)

        hand_tab = ttk.Frame(self.notebook, padding=12)
        scenario_tab = ttk.Frame(self.notebook, padding=12)
        convergence_tab = ttk.Frame(self.notebook, padding=12)

        self.notebook.add(hand_tab, text="Poker Odds")
        self.notebook.add(scenario_tab, text="Compare Opponents")
        self.notebook.add(
            convergence_tab, text="Simulation Size & Speed"
        )

        self.create_hand_tab(self.scrollable_frame(hand_tab))
        self.create_scenario_tab(self.scrollable_frame(scenario_tab))
        self.create_convergence_tab(
            self.scrollable_frame(convergence_tab)
        )

        for rank, suit in self.player_cards + self.community_cards:
            rank.trace_add("write", self.update_card_summary)
            suit.trace_add("write", self.update_card_summary)

        self.update_card_summary()

    def scrollable_frame(self, parent):
        """Create a frame with vertical scrolling."""

        background = ttk.Style().lookup("TFrame", "background")

        canvas = tk.Canvas(
            parent,
            bg=background,
            highlightthickness=0
        )

        scrollbar = ttk.Scrollbar(
            parent,
            orient="vertical",
            command=canvas.yview
        )

        content = ttk.Frame(canvas)

        window = canvas.create_window(
            (0, 0),
            window=content,
            anchor="nw"
        )

        canvas.configure(yscrollcommand=scrollbar.set)

        content.bind(
            "<Configure>",
            lambda event: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(
                window, width=event.width
            )
        )

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        return content

    def create_hand_tab(self, parent):
        """Create the interactive table and individual hand analysis."""
        ttk.Label(
            parent,
            text=(
                "Select your two cards and any known community cards.\n"
                "Leave unknown community cards empty.\n"
                "The simulator randomly generates the remaining cards "
                "to estimate your chances of winning."
            ),
            font=("Arial", 12),
            wraplength=600,
            justify="center"
        ).pack(pady=8)

        self.table = PokerTable(parent, RANKS, SUITS)

        self.player_cards = self.table.player_cards
        self.community_cards = self.table.community_cards

        settings = ttk.LabelFrame(
            parent, text="Simulation Settings", padding=10
        )
        settings.pack(fill="x", pady=5)

        ttk.Label(
            settings, text="Number of opponents:"
        ).grid(row=0, column=0, padx=8, pady=5)

        ttk.Spinbox(
            settings,
            from_=1,
            to=22,
            textvariable=self.opponents,
            width=8
        ).grid(row=0, column=1, padx=8)

        ttk.Label(
            settings, text="Number of simulations:"
        ).grid(row=0, column=2, padx=8, pady=5)

        ttk.Entry(
            settings,
            textvariable=self.simulations,
            width=12
        ).grid(row=0, column=3, padx=8)

        buttons = ttk.Frame(parent)
        buttons.pack(pady=8)

        run_button = ttk.Button(
            buttons,
            text="Run Simulation",
            command=self.run_simulation
        )
        run_button.pack(side="left", padx=10)

        reset_button = ttk.Button(
            buttons,
            text="Reset",
            command=self.reset
        )
        reset_button.pack(side="left", padx=10)

        self.action_buttons.extend([run_button, reset_button])

        results_frame = ttk.LabelFrame(
            parent, text="Simulation Results", padding=12
        )

        results_frame = ttk.LabelFrame(
            parent, text="Simulation Results", padding=12
        )
        results_frame.pack(fill="x", pady=5)

        results = (
            ("WIN", self.win_result, "#7BDBA5"),
            ("LOSS", self.loss_result, "#F38B89"),
            ("TIE", self.tie_result, "#E3C784")
        )

        for i, (label, variable, color) in enumerate(results):
            results_frame.columnconfigure(i, weight=1)

            ttk.Label(
                results_frame,
                text=label,
                font=("Arial", 12, "bold")
            ).grid(row=0, column=i, pady=5)

            ttk.Label(
                results_frame,
                textvariable=variable,
                font=("Arial", 26, "bold"),
                foreground=color
            ).grid(row=1, column=i, pady=5)

        # Create a horizontal probability bar.
        self.probability_bar = tk.Canvas(
            results_frame,
            width=450,
            height=18,
            bg="#27362E",
            highlightthickness=0
        )

        self.probability_bar.grid(
            row=2, column=0, columnspan=3, pady=12
        )

        self.hand_explanation = ttk.Label(
            results_frame,
            text="Run a simulation to calculate your probabilities.",
            font=("Arial", 12),
            wraplength=500,
            justify="center"
        )

        self.hand_explanation.grid(
            row=3, column=0, columnspan=3, pady=8
        )

        ttk.Label(
            parent,
            textvariable=self.status,
            wraplength=700
        ).pack(pady=5)

    def create_scenario_tab(self, parent):
        """Create controls and a graph for opponent comparisons."""
        ttk.Label(
            parent,
            text="Scenario Comparison",
            font=("Arial", 18, "bold")
        ).pack(pady=(5, 8))

        ttk.Label(
            parent,
            text=(
                "Compare the selected hand against different "
                "numbers of opponents."
            ),
            wraplength=700
        ).pack(pady=5)

        ttk.Label(
            parent,
            textvariable=self.card_summary,
            wraplength=700
        ).pack(pady=5)

        settings = ttk.LabelFrame(
            parent, text="Comparison Settings", padding=12
        )
        settings.pack(fill="x", pady=8)

        ttk.Label(
            settings, text="Maximum opponents:"
        ).grid(row=0, column=0, padx=8, pady=5)

        ttk.Spinbox(
            settings,
            from_=1,
            to=22,
            textvariable=self.scenario_max,
            width=8
        ).grid(row=0, column=1, padx=8)

        ttk.Label(
            settings, text="Trials per scenario:"
        ).grid(row=0, column=2, padx=8, pady=5)

        ttk.Entry(
            settings,
            textvariable=self.scenario_trials,
            width=12
        ).grid(row=0, column=3, padx=8)

        button = ttk.Button(
            parent,
            text="Compare Scenarios",
            command=self.run_scenario_comparison
        )
        button.pack(pady=8)

        self.action_buttons.append(button)

        self.scenario_figure = Figure(figsize=(7, 4))
        self.scenario_canvas = FigureCanvasTkAgg(
            self.scenario_figure, master=parent
        )

        self.scenario_canvas.get_tk_widget().configure(
            height=340
        )

        self.scenario_canvas.get_tk_widget().pack(
            fill="x", pady=10
        )

        self.clear_plot(
            self.scenario_figure,
            self.scenario_canvas,
            "Run a scenario comparison to display results."
        )

        ttk.Label(
            parent,
            textvariable=self.scenario_explanation,
            font=("Arial", 12),
            wraplength=600,
            justify="left"
        ).pack(pady=10)

        ttk.Label(
            parent,
            textvariable=self.scenario_status,
            wraplength=700
        ).pack(pady=8)

    def create_convergence_tab(self, parent):
        """Create controls and graphs for convergence and runtime."""
        ttk.Label(
            parent,
            text="Convergence and Runtime Analysis",
            font=("Arial", 18, "bold")
        ).pack(pady=(5, 8))

        ttk.Label(
            parent,
            text=(
                "Explore how simulation count affects probability "
                "estimates and execution time."
            ),
            wraplength=700
        ).pack(pady=5)

        ttk.Label(
            parent,
            textvariable=self.card_summary,
            wraplength=700
        ).pack(pady=5)

        settings = ttk.LabelFrame(
            parent, text="Analysis Settings", padding=12
        )
        settings.pack(fill="x", pady=8)

        ttk.Label(
            settings, text="Number of opponents:"
        ).grid(row=0, column=0, padx=8, pady=5)

        ttk.Spinbox(
            settings,
            from_=1,
            to=22,
            textvariable=self.opponents,
            width=8
        ).grid(row=0, column=1, padx=8)

        ttk.Label(
            settings,
            text="Simulation sizes: 100, 500, 1,000, 5,000, 10,000",
            wraplength=500
        ).grid(
            row=1, column=0, columnspan=4,
            padx=8, pady=8
        )

        ttk.Label(
            settings,
            text=(
                "Compare smaller and larger simulations to see "
                "how the estimated probability and calculation "
                "time change."
            ),
            wraplength=500,
            justify="left"
        ).grid(
            row=2, column=0, columnspan=4,
            padx=8, pady=5
        )

        button = ttk.Button(
            parent,
            text="Run Convergence Analysis",
            command=self.run_convergence_analysis
        )
        button.pack(pady=8)

        self.action_buttons.append(button)

        graphs = ttk.Notebook(parent)
        graphs.pack(fill="both", expand=True)

        self.convergence_figure = Figure(figsize=(7, 4))
        self.runtime_figure = Figure(figsize=(7, 4))

        self.convergence_canvas = FigureCanvasTkAgg(
            self.convergence_figure,
            master=parent
        )

        self.runtime_canvas = FigureCanvasTkAgg(
            self.runtime_figure,
            master=parent
        )

        self.convergence_canvas.get_tk_widget().configure(
            height=340
        )

        self.convergence_canvas.get_tk_widget().pack(
            fill="x", pady=10
        )

        self.runtime_canvas.get_tk_widget().configure(
            height=340
        )

        self.runtime_canvas.get_tk_widget().pack(
            fill="x", pady=10
        )


        self.clear_plot(
            self.convergence_figure,
            self.convergence_canvas,
            "Run an analysis to display probability convergence."
        )

        self.clear_plot(
            self.runtime_figure,
            self.runtime_canvas,
            "Run an analysis to display computational runtime."
        )

        ttk.Label(
            parent,
            textvariable=self.convergence_explanation,
            font=("Arial", 12),
            wraplength=600,
            justify="left"
        ).pack(pady=10)

        ttk.Label(
            parent,
            textvariable=self.convergence_status,
            wraplength=700
        ).pack(pady=8)

    @staticmethod
    def clear_plot(figure, canvas, message):
        """Display a placeholder before calculating results."""

        figure.clear()
        figure.set_facecolor("#181F1B")

        figure.text(
            0.5,
            0.5,
            message,
            ha="center",
            va="center",
            fontsize=12,
            color="#F3F0E5"
        )

        canvas.draw()

    def update_card_summary(self, *args):
        """Update the selected card summary across analysis tabs."""
        player = [
            f"{rank.get()}{SYMBOLS[suit.get()]}"
            for rank, suit in self.player_cards
            if rank.get() and suit.get()
        ]

        community = [
            f"{rank.get()}{SYMBOLS[suit.get()]}"
            for rank, suit in self.community_cards
            if rank.get() and suit.get()
        ]

        player_text = " ".join(player) or "Not selected"
        board_text = " ".join(community) or "None"

        self.card_summary.set(
            f"Your hand: {player_text} | Community: {board_text}"
        )

    def invalidate_results(self, *sections):
        """Clear results when their input settings change."""

        if self.busy and self.job_section in sections:
            self.job_invalidated = True

        if "hand" in sections and self.win_result.get() != "—":

            self.win_result.set("—")
            self.loss_result.set("—")
            self.tie_result.set("—")

            self.probability_bar.delete("all")

            self.hand_explanation.configure(
                text="Settings changed. Run the simulation again."
            )

            self.status.set("Ready")

        if "scenario" in sections and self.scenario_explanation.get():

            self.scenario_explanation.set("")

            self.clear_plot(
                self.scenario_figure,
                self.scenario_canvas,
                "Settings changed. Run the comparison again."
            )

            self.scenario_status.set("Ready")

        if (
            "convergence" in sections
            and self.convergence_explanation.get()
        ):

            self.convergence_explanation.set("")

            self.clear_plot(
                self.convergence_figure,
                self.convergence_canvas,
                "Settings changed. Run the analysis again."
            )

            self.clear_plot(
                self.runtime_figure,
                self.runtime_canvas,
                "Settings changed. Run the analysis again."
            )

            self.convergence_status.set("Ready")

    def get_selected_cards(self):
        """Validate card selections and create backend Card objects."""
        player_cards = []
        community_cards = []
        selected = []
        empty_community = False

        for rank, suit in self.player_cards:
            rank_value = rank.get()
            suit_value = suit.get()

            if not rank_value or not suit_value:
                raise ValueError("Select both player cards.")

            selected.append((rank_value, suit_value))

            player_cards.append(
                Card(RANKS.index(rank_value) + 2, suit_value)
            )

        for rank, suit in self.community_cards:
            rank_value = rank.get()
            suit_value = suit.get()

            if bool(rank_value) != bool(suit_value):
                raise ValueError(
                    "Select both a rank and suit for each card."
                )

            if not rank_value:
                empty_community = True
                continue

            if empty_community:
                raise ValueError(
                    "Select community cards in order."
                )

            selected.append((rank_value, suit_value))

            community_cards.append(
                Card(RANKS.index(rank_value) + 2, suit_value)
            )

        if len(community_cards) not in (0, 3, 4, 5):
            raise ValueError(
                "Select 0, 3, 4, or 5 community cards."
            )

        if len(selected) != len(set(selected)):
            raise ValueError("Duplicate cards are not allowed.")

        return player_cards, community_cards

    @staticmethod
    def read_integer(variable, label, maximum=None):
        """Read and validate a positive integer from a GUI field."""
        try:
            value = int(variable.get())
        except ValueError:
            raise ValueError(
                f"{label} must be a whole number."
            ) from None

        if value < 1:
            raise ValueError(f"{label} must be positive.")

        if maximum is not None and value > maximum:
            raise ValueError(
                f"{label} must be between 1 and {maximum}."
            )

        return value

    def validate_inputs(self):
        """Validate inputs required for an individual simulation."""
        player_cards, community_cards = self.get_selected_cards()

        opponents = self.read_integer(
            self.opponents, "Number of opponents", 22
        )

        simulations = self.read_integer(
            self.simulations, "Number of simulations"
        )

        return player_cards, community_cards, opponents, simulations

    @staticmethod
    def execute_job(result_queue, task):
        """Execute a simulation task without accessing Tkinter."""
        try:
            result_queue.put((True, task()))
        except Exception as error:
            result_queue.put((False, error))

    def start_job(self, task, callback, status, description, section):
        """Start a background simulation and schedule result polling."""
        if self.busy:
            return

        self.job_section = section
        self.job_invalidated = False
        self.busy = True
        self.job_callback = callback
        self.job_status = status
        self.job_description = description

        for button in self.action_buttons:
            button.configure(state="disabled")

        status.set("Running analysis. Please wait...")

        worker = threading.Thread(
            target=self.execute_job,
            args=(self.job_queue, task),
            daemon=True
        )

        worker.start()
        self.root.after(50, self.poll_job)

    def poll_job(self):
        """Check for completed work and update the GUI safely."""
        try:
            success, result = self.job_queue.get_nowait()
        except queue.Empty:
            self.root.after(50, self.poll_job)
            return

        try:
            if self.job_invalidated:
                self.job_status.set(
                    "Inputs changed. Run the analysis again."
                )

            elif success:
                self.job_callback(result)

                self.job_status.set(
                    f"Completed | {self.job_description}"
                )
            else:
                raise result

        except Exception as error:
            self.show_error(self.job_status, error)

        finally:
            self.busy = False

            for button in self.action_buttons:
                button.configure(state="normal")

    def show_error(self, status, error):
        """Display an input or simulation error to the user."""
        status.set("Unable to complete analysis.")

        messagebox.showerror(
            "Analysis Error",
            str(error),
            parent=self.root
        )

    def run_simulation(self):
        """Run an individual hand simulation in the background."""
        try:
            hero, board, opponents, trials = self.validate_inputs()

            description = (
                f"{self.card_summary.get()} | "
                f"{opponents} opponent(s), {trials:,} trials"
            )

            self.start_job(
                lambda: simulate(hero, board, opponents, trials),
                self.display_simulation_results,
                self.status,
                description,
                section="hand"
            )



        except ValueError as error:
            self.show_error(self.status, error)

    def display_simulation_results(self, results):
        """Display simulation probabilities and a colored bar."""

        probabilities = calculate_probabilities(results)

        win = probabilities["win_probability"]
        loss = probabilities["loss_probability"]
        tie = probabilities["tie_probability"]

        self.win_result.set(f"{win:.2%}")
        self.loss_result.set(f"{loss:.2%}")
        self.tie_result.set(f"{tie:.2%}")

        # Clear the previous probability bar.
        self.probability_bar.delete("all")

        width = 450
        height = 18
        start = 0

        segments = (
            (win, "#7BDBA5"),
            (loss, "#F38B89"),
            (tie, "#E3C784")
        )

        # Draw each outcome according to its probability.
        for probability, color in segments:
            end = start + probability * width

            self.probability_bar.create_rectangle(
                start, 0, end, height,
                fill=color,
                outline=""
            )

            start = end

        # Explain the results using the actual outcome counts.
        total = sum(results.values())

        self.hand_explanation.configure(
            text=(
                f"Your hand won {results['wins']:,}, "
                f"lost {results['losses']:,} and "
                f"tied {results['ties']:,} out of "
                f"{total:,} simulated games."
            )
        )

    def run_scenario_comparison(self):
        """Compare probabilities across a range of opponents."""
        try:
            hero, board = self.get_selected_cards()

            maximum = self.read_integer(
                self.scenario_max, "Maximum opponents", 22
            )

            trials = self.read_integer(
                self.scenario_trials, "Trials per scenario"
            )

            counts = list(range(1, maximum + 1))

            description = (
                f"{self.card_summary.get()} | "
                f"1-{maximum} opponents, {trials:,} trials each"
            )

            self.start_job(
                lambda: compare_opponents(
                    hero, board, counts, trials
                ),
                self.display_scenario_results,
                self.scenario_status,
                description,
                section="scenario"
            )

        except ValueError as error:
            self.show_error(self.scenario_status, error)

    def display_scenario_results(self, data):
        """Display the comparison graph and explain the results."""

        plot_opponent_comparison(data, self.scenario_figure)
        self.scenario_canvas.draw()

        first = data[0]
        last = data[-1]

        self.scenario_explanation.set(
            f"Against {first['num_opponents']} opponent(s), "
            f"your estimated chance of winning is "
            f"{first['win_probability']:.1%}. "
            f"Against {last['num_opponents']} opponent(s), "
            f"it is {last['win_probability']:.1%}.\n\n"
            "More opponents generally reduce your chance "
            "of winning because more players can have "
            "a stronger hand."
        )

    def run_convergence_analysis(self):
        """Analyze simulation convergence and execution time."""
        try:
            hero, board = self.get_selected_cards()

            opponents = self.read_integer(
                self.opponents, "Number of opponents", 22
            )

            counts = self.trial_counts

            description = (
                f"{self.card_summary.get()} | "
                f"{opponents} opponent(s), "
                f"{counts[0]:,}-{counts[-1]:,} trials"
            )

            self.start_job(
                lambda: analyze_convergence(
                    hero, board, opponents, counts
                ),
                self.display_convergence_results,
                self.convergence_status,
                description,
                section="convergence"
            )

        except ValueError as error:
            self.show_error(self.convergence_status, error)

    def display_convergence_results(self, data):
        """Display the graphs and explain the results."""

        plot_convergence(data, self.convergence_figure)
        plot_runtime(data, self.runtime_figure)

        self.convergence_canvas.draw()
        self.runtime_canvas.draw()

        first = data[0]
        last = data[-1]

        self.convergence_explanation.set(
            f"With {first['num_simulations']:,} simulations, "
            f"the estimated win probability was "
            f"{first['win_probability']:.1%}.\n"
            f"With {last['num_simulations']:,} simulations, "
            f"it was {last['win_probability']:.1%}.\n\n"
            f"The calculation time changed from "
            f"{first['elapsed_time']:.3f} seconds to "
            f"{last['elapsed_time']:.3f} seconds.\n\n"
            "More simulations generally reduce random "
            "uncertainty, but require more computational time."
        )

    def reset(self):
        """Restore default settings and clear all analysis results."""
        if self.busy:
            return

        for rank, suit in self.player_cards + self.community_cards:
            rank.set("")
            suit.set("")

        self.opponents.set("3")
        self.simulations.set("1000")
        self.scenario_max.set("6")
        self.scenario_trials.set("1000")


        self.win_result.set("—")
        self.loss_result.set("—")
        self.tie_result.set("—")

        self.probability_bar.delete("all")

        self.hand_explanation.configure(
            text="Run a simulation to calculate your probabilities."
        )

        self.status.set("Ready")
        self.scenario_status.set("Ready")
        self.convergence_status.set("Ready")

        self.scenario_explanation.set("")
        self.convergence_explanation.set("")

        self.clear_plot(
            self.scenario_figure,
            self.scenario_canvas,
            "Run a scenario comparison to display results."
        )

        self.clear_plot(
            self.convergence_figure,
            self.convergence_canvas,
            "Run an analysis to display probability convergence."
        )

        self.clear_plot(
            self.runtime_figure,
            self.runtime_canvas,
            "Run an analysis to display computational runtime."
        )


def launch_gui():
    """Initialize and launch the Tkinter application."""
    root = tk.Tk()
    PokerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()
