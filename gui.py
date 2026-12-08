import tkinter as tk
from tkinter import ttk, messagebox
from cards import Card
from simulation import simulate

RANKS = ("2", "3", "4", "5", "6", "7", "8", "9",
         "10", "J", "Q", "K", "A")

SUITS = ("hearts", "diamonds", "clubs", "spades")


class PokerGUI:

    def __init__(self, root):
        self.root = root
        self.root.title("Texas Hold'em Poker Probability Simulator")
        self.root.geometry("850x650")
        self.root.minsize(800, 600)

        self.player_cards = []
        self.community_cards = []

        self.opponents = tk.StringVar(value="3")
        self.simulations = tk.StringVar(value="1000")

        self.win_result = tk.StringVar(value="Not calculated")
        self.loss_result = tk.StringVar(value="Not calculated")
        self.tie_result = tk.StringVar(value="Not calculated")
        self.status = tk.StringVar(value="Ready")

        self.create_widgets()

    def create_widgets(self):
        main = ttk.Frame(self.root, padding=25)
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
        ).pack(pady=(0, 20))

        player_frame = ttk.LabelFrame(
            main, text="Player Cards", padding=15
        )
        player_frame.pack(fill="x", pady=8)

        for i in range(2):
            card = self.create_card_selector(
                player_frame, f"Card {i + 1}", i
            )
            self.player_cards.append(card)

        community_frame = ttk.LabelFrame(
            main, text="Community Cards", padding=15
        )
        community_frame.pack(fill="x", pady=8)

        card_labels = (
            "Flop 1", "Flop 2", "Flop 3", "Turn", "River"
        )

        for i, label in enumerate(card_labels):
            card = self.create_card_selector(
                community_frame, label, i
            )
            self.community_cards.append(card)

        settings_frame = ttk.LabelFrame(
            main, text="Simulation Settings", padding=15
        )
        settings_frame.pack(fill="x", pady=8)

        ttk.Label(
            settings_frame, text="Number of opponents:"
        ).grid(row=0, column=0, padx=10, pady=5)

        ttk.Spinbox(
            settings_frame,
            from_=1,
            to=22,
            textvariable=self.opponents,
            width=10
        ).grid(row=0, column=1, padx=10)

        ttk.Label(
            settings_frame, text="Number of simulations:"
        ).grid(row=0, column=2, padx=10, pady=5)

        ttk.Entry(
            settings_frame,
            textvariable=self.simulations,
            width=12
        ).grid(row=0, column=3, padx=10)

        button_frame = ttk.Frame(main)
        button_frame.pack(pady=15)

        ttk.Button(
            button_frame,
            text="Run Simulation",
            command=self.run_simulation
        ).pack(side="left", padx=10)

        ttk.Button(
            button_frame,
            text="Reset",
            command=self.reset
        ).pack(side="left", padx=10)

        results_frame = ttk.LabelFrame(
            main, text="Simulation Results", padding=20
        )
        results_frame.pack(fill="x", pady=8)

        results = (
            ("Win Probability", self.win_result),
            ("Loss Probability", self.loss_result),
            ("Tie Probability", self.tie_result)
        )

        for i, (label, variable) in enumerate(results):
            results_frame.columnconfigure(i, weight=1)

            ttk.Label(
                results_frame,
                text=label,
                font=("Arial", 13, "bold")
            ).grid(row=0, column=i, pady=5)

            ttk.Label(
                results_frame,
                textvariable=variable,
                font=("Arial", 18)
            ).grid(row=1, column=i, pady=5)

        ttk.Label(
            main,
            textvariable=self.status
        ).pack(pady=10)

    def create_card_selector(self, parent, label, column):
        parent.columnconfigure(column, weight=1)

        frame = ttk.Frame(parent, padding=5)
        frame.grid(row=0, column=column)

        rank = tk.StringVar()
        suit = tk.StringVar()

        ttk.Label(frame, text=label).pack(pady=3)

        ttk.Combobox(
            frame,
            textvariable=rank,
            values=("",) + RANKS,
            state="readonly",
            width=8
        ).pack(pady=3)

        ttk.Combobox(
            frame,
            textvariable=suit,
            values=("",) + SUITS,
            state="readonly",
            width=10
        ).pack(pady=3)

        return rank, suit

    def validate_inputs(self):
        selected_cards = []
        community_count = 0
        empty_community = False

        for rank, suit in self.player_cards:
            if not rank.get() or not suit.get():
                raise ValueError("Select both player cards.")

            selected_cards.append((rank.get(), suit.get()))

        for rank, suit in self.community_cards:
            rank_value = rank.get()
            suit_value = suit.get()

            if bool(rank_value) != bool(suit_value):
                raise ValueError(
                    "Select both a rank and suit for each known card."
                )

            if not rank_value:
                empty_community = True
                continue

            if empty_community:
                raise ValueError(
                    "Select community cards in order."
                )

            selected_cards.append((rank_value, suit_value))
            community_count += 1

        if community_count not in (0, 3, 4, 5):
            raise ValueError(
                "Select 0, 3, 4, or 5 community cards."
            )

        if len(selected_cards) != len(set(selected_cards)):
            raise ValueError("Duplicate cards are not allowed.")

        try:
            opponents = int(self.opponents.get())
            simulations = int(self.simulations.get())
        except ValueError:
            raise ValueError(
                "Opponents and simulations must be whole numbers."
            )

        if not 1 <= opponents <= 22:
            raise ValueError(
                "The number of opponents must be between 1 and 22."
            )

        if simulations < 1:
            raise ValueError(
                "The number of simulations must be positive."
            )

    def run_simulation(self):
        """Run the simulation and display the probabilities."""

        try:
            self.validate_inputs()

            player_cards = []
            community_cards = []

            for rank, suit in self.player_cards:
                rank_value = RANKS.index(rank.get()) + 2
                player_cards.append(Card(rank_value, suit.get()))

            for rank, suit in self.community_cards:
                if rank.get():
                    rank_value = RANKS.index(rank.get()) + 2
                    community_cards.append(
                        Card(rank_value, suit.get())
                    )

            opponents = int(self.opponents.get())
            simulations = int(self.simulations.get())

            self.status.set("Running simulation...")
            self.root.update_idletasks()

            results = simulate(
                player_cards,
                community_cards,
                opponents,
                simulations
            )

            win = results["wins"] / simulations * 100
            loss = results["losses"] / simulations * 100
            tie = results["ties"] / simulations * 100

            self.win_result.set(f"{win:.2f}%")
            self.loss_result.set(f"{loss:.2f}%")
            self.tie_result.set(f"{tie:.2f}%")

            self.status.set("Simulation completed.")

        except ValueError as error:
            self.status.set("Invalid inputs")
            messagebox.showerror("Input Error", str(error))

    def reset(self):
        for rank, suit in self.player_cards + self.community_cards:
            rank.set("")
            suit.set("")

        self.opponents.set("3")
        self.simulations.set("1000")

        self.win_result.set("Not calculated")
        self.loss_result.set("Not calculated")
        self.tie_result.set("Not calculated")
        self.status.set("Ready")


def launch_gui():
    root = tk.Tk()
    PokerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    launch_gui()
