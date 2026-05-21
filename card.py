# card.py
# Represents one playing card. Has a rank (like "Ace") and a suit (like "Spades")
# and a numeric value so we can do math on it when scoring hands.
# I built this the same way Daniel built his Card class for the blackjack demo.

class Card:

    # Class-level dictionary — defined on the class itself, not inside __init__.
    # That means every Card shares this one dictionary instead of each card storing its own copy.
    # It maps rank names to numbers so we can compare cards mathematically.
    RANK_VALUES = {
        "Two": 2, "Three": 3, "Four": 4, "Five": 5, "Six": 6,
        "Seven": 7, "Eight": 8, "Nine": 9, "Ten": 10,
        "Jack": 11, "Queen": 12, "King": 13, "Ace": 14
    }

    def __init__(self, rank="Two", suit="Clubs"):
        self.rank = rank
        self.suit = suit
        # Dictionary lookup — pass a key in square brackets, get the value back.
        # self.RANK_VALUES["Ace"] returns 14. This is how I convert a rank name into a number for scoring.
        self.value = self.RANK_VALUES[rank]

    # __repr__ is a dunder (double-underscore) method — Python calls it automatically when you print the object.
    # Without it, print(card) would show something useless like <card.Card object at 0x7f...>.
    def __repr__(self):
        return f"[{self.rank} of {self.suit}]"
