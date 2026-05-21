# players.py
# Defines the player classes using inheritance
# CmpPlayer = the base class (computer player behavior by default)
# HmnPlayer = child class — overrides the action method to take keyboard input
# The game manager can loop through all players and call .decide_action() on each
# without caring which type they are. That's the polymorphism part.
#
# --- What I learned building this ---
# Inheritance means HmnPlayer gets everything CmpPlayer has for free.
# I only had to override decide_action() because that's the only thing
# that's different between a human and a computer player.
# The base class handles cards, chips, folding — all shared between both types.


class CmpPlayer:
    """Base player class — behaves as a computer opponent."""

    def __init__(self, name, chips=1000):
        self.name    = name
        self.chips   = chips
        self.hand    = []       # This player's hole cards (2 cards)
        self.folded  = False
        self.score   = 0        # Hand score set during evaluation
        self.hand_name = ""     # Human-readable hand name (e.g. "Two Pair")

    def receive_card(self, card):
        self.hand.append(card)

    def clear_hand(self):
        """Reset for a new hand."""
        self.hand      = []
        self.folded    = False
        self.score     = 0
        self.hand_name = ""

    def show_hand(self):
        print(f"\n  {self.name}'s cards:")
        for card in self.hand:
            print(f"    {card}")
        if self.hand_name:
            print(f"    Best hand: {self.hand_name}")

    def decide_action(self, community_cards, current_bet=0, to_call=0, min_raise=50):
        # Note: This AI decision logic was suggested by AI assistance. I understand the concept but did not write this from scratch.
        # I upgraded this from the original version which only looked at hole cards.
        # The old version never checked the board so bots couldn't know if they hit a pair.
        # Now it compares hole card values against community card values to find real hands.
        from random import randint

        if len(self.hand) < 2:
            return "check" if to_call == 0 else "call"

        # Pull the numeric value out of each hole card (Ace=14, King=13, etc.)
        v1 = self.hand[0].value
        v2 = self.hand[1].value

        # Pull numeric values from all community cards into a plain list
        # so we can use .count() to check for matches.
        # List comprehension — shorthand for a for loop that builds a list. One line instead of four.
        board_values = [c.value for c in community_cards]

        # .count() tells us how many times our hole card value appears on the board
        # hits1=1 means one board card matches hole card 1 — we have a pair
        # hits1=2 means two board cards match — we have trips
        hits1 = board_values.count(v1)
        hits2 = board_values.count(v2)

        # Build True/False flags for each hand strength level
        pocket_pair  = (v1 == v2)                                     # both hole cards match each other
        has_trips    = pocket_pair and hits1 >= 1                     # pocket pair + board match = trips
        has_two_pair = not pocket_pair and hits1 >= 1 and hits2 >= 1  # both hole cards hit the board
        has_pair     = pocket_pair or hits1 >= 1 or hits2 >= 1        # any kind of pair
        high_card    = max(v1, v2)

        # Bluff: 1 in 5 chance to raise on a weak hand — keeps opponents guessing
        # randint(1,5) picks a random number 1-5, so ==1 fires 20% of the time
        bluffing = (not has_pair) and (randint(1, 5) == 1)
        if bluffing:
            return ("raise", min_raise)

        # Strong hand — raise to build the pot
        if has_trips or has_two_pair or (pocket_pair and high_card >= 10):
            return "raise"

        # Medium hand — call small bets, raise if we have a high pair
        if has_pair or high_card >= 12:
            if to_call == 0:
                return "check"
            if to_call <= min_raise:
                return "call"
            return ("raise", min_raise) if high_card >= 12 else "call"

        # Weak hand — fold if it costs anything, check for free
        return "fold" if to_call > 0 else "check"

    def __repr__(self):
        return f"{self.name} (${self.chips})"


class HmnPlayer(CmpPlayer):
    """
    Human player — inherits everything from CmpPlayer.
    Only overrides decide_action so the player gets to type their choice.
    """

    def decide_action(self, community_cards, current_bet=0, to_call=0, min_raise=50):
        """Show the player their hand and ask what they want to do."""
        self.show_hand()

        if community_cards:
            print(f"\n  Community cards: {' '.join(str(c) for c in community_cards)}")

        if to_call > 0:
            print(f"\n  Current bet: ${current_bet}   Your cost to call: ${to_call}")
            prompt = "\n  fold / call / raise (f/c/r): "
        elif current_bet > 0:
            print(f"\n  No raise yet — you're covered. Check or raise?")
            prompt = "\n  check / raise / fold (c/r/f): "
        else:
            print(f"\n  No bet yet — you can check for free.")
            prompt = "\n  check / raise / fold (c/r/f): "

        while True:
            choice = input(prompt).lower().strip()
            words  = choice.split()
            verb   = words[0] if words else ""
            rest   = words[1].lstrip("$") if len(words) > 1 else ""

            if not verb:
                continue

            if verb in ["fold", "f"]:
                return "fold"

            elif verb in ["call", "c"]:
                if to_call > 0:
                    return "call"
                return "check"  # "c" doubles as check when there's no bet

            elif verb in ["check", "ch", "x"]:
                if to_call == 0:
                    return "check"
                print(f"  Can't check — there's ${to_call} to call (f/c/r).")

            elif verb in ["raise", "r", "bet", "b"]:
                eff_min = min(min_raise, self.chips)

                # Accept inline amount: "raise 450" or "raise $450" or just "raise"
                if rest:
                    if rest in ["all", "a", "allin"]:
                        return ("raise", self.chips)
                    try:
                        val = int(rest)
                        if val < eff_min:
                            print(f"  Minimum raise is ${eff_min}.")
                        elif val > self.chips:
                            print(f"  You only have ${self.chips}.")
                        else:
                            return ("raise", val)
                        continue
                    except ValueError:
                        print(f"  '{rest}' is not a number. Try: raise 200")
                        continue

                # No inline amount — prompt on the next line
                print(f"  You have ${self.chips}. Raise by how much? (min ${eff_min}, or 'all' to go all-in)")
                while True:
                    raw = input("  Raise by $").strip().lower().lstrip("$")
                    if raw in ["all", "a", "allin"]:
                        return ("raise", self.chips)
                    try:
                        amount = int(raw)
                    except ValueError:
                        print("  Enter a number (or 'all').")
                        continue
                    if amount < eff_min:
                        print(f"  Minimum raise is ${eff_min}.")
                    elif amount > self.chips:
                        print(f"  You only have ${self.chips}.")
                    else:
                        return ("raise", amount)

            else:
                if to_call > 0:
                    print("  Type fold, call, or raise  (f/c/r) — e.g. raise 200")
                else:
                    print("  Type check, raise, or fold  (c/r/f) — e.g. raise 200")
