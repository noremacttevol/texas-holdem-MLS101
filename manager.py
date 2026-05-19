# manager.py
# The TexasHoldemManager class controls the whole game.
# It handles: dealing, betting rounds, evaluating hands, finding the winner.
# This is the equivalent of Daniel's BlackJackManager — the brain of the operation.
#
# I picked Texas Hold'em because I like the movie Tombstone.
# Doc Holliday plays poker in it. Seemed like the right call.

from deck import Deck
from players import CmpPlayer, HmnPlayer
from random import choice as rand_choice


class TexasHoldemManager:

    # Computer player name pool — pulled from Tombstone character names for fun
    COMP_NAMES = ["Doc", "Virgil", "Morgan", "Wyatt", "Turkey Creek", "Texas Jack"]

    # Blind amounts
    SMALL_BLIND = 25
    BIG_BLIND   = 50

    # Tombstone lines for when someone folds and leaves the table
    FOLD_QUOTES = [
        "Well... bye.",
        "It appears the strain was more than he could bear.",
        "He's gone to his reward.",
        "Are you gonna do something or just stand there and bleed?",
    ]

    def __init__(self):
        self.deck            = Deck()
        self.players         = []
        self.community_cards = []
        self.pot             = 0
        self.btn_idx         = 0  # index of the dealer/button — advances each hand

    # ── HAND EVALUATION ──────────────────────────────────────────────────────
    # Works on all 7 cards at once (2 hole + 5 community).
    # Checks for each hand type from best to worst and returns the first match.

    def evaluate_hand(self, hole_cards, community_cards):
        """
        Look at all 7 cards and return (score, hand_name).
        Higher score = better hand.
        """
        all_cards = hole_cards + community_cards
        values    = sorted([c.value for c in all_cards], reverse=True)
        suits     = [c.suit for c in all_cards]

        # Count how many of each value we have
        value_counts = {}
        for v in values:
            value_counts[v] = value_counts.get(v, 0) + 1

        # Sort counts so the highest count is first
        counts = sorted(value_counts.values(), reverse=True)

        # Check for flush — 5 or more cards of the same suit
        suit_counts = {}
        for s in suits:
            suit_counts[s] = suit_counts.get(s, 0) + 1
        has_flush = any(count >= 5 for count in suit_counts.values())

        # Check for straight — any 5 consecutive values in the hand
        unique_values = sorted(set(values), reverse=True)
        has_straight  = False
        straight_high = 0

        for i in range(len(unique_values) - 4):
            if unique_values[i] - unique_values[i + 4] == 4:
                has_straight  = True
                straight_high = unique_values[i]
                break

        # Ace-low straight: A-2-3-4-5 (the "wheel" in poker)
        if not has_straight and set([14, 2, 3, 4, 5]).issubset(set(values)):
            has_straight  = True
            straight_high = 5

        # Determine hand type (best to worst)
        if has_straight and has_flush:
            return 8, "Straight Flush"
        if counts[0] == 4:
            return 7, "Four of a Kind"
        if counts[0] == 3 and len(counts) > 1 and counts[1] >= 2:
            return 6, "Full House"
        if has_flush:
            return 5, "Flush"
        if has_straight:
            return 4, "Straight"
        if counts[0] == 3:
            return 3, "Three of a Kind"
        if counts[0] == 2 and len(counts) > 1 and counts[1] == 2:
            return 2, "Two Pair"
        if counts[0] == 2:
            return 1, "One Pair"

        # High card — use the highest card value as a tiebreaker
        return 0, "High Card"

    # ── SETUP ────────────────────────────────────────────────────────────────

    def setup_players(self):
        name = input("  Enter your name, friend: ").strip() or "Stranger"
        self.players = [HmnPlayer(name, chips=1000)]

        used_names = []
        for _ in range(3):
            available = [n for n in self.COMP_NAMES if n not in used_names]
            comp_name = rand_choice(available)
            used_names.append(comp_name)
            self.players.append(CmpPlayer(comp_name, chips=1000))

        print("\n  Players at the table:")
        for p in self.players:
            print(f"    {p.name} — ${p.chips}")

    # ── DEALING ──────────────────────────────────────────────────────────────

    def deal_hole_cards(self):
        """Deal 2 cards to each player."""
        for _ in range(2):
            for player in self.players:
                player.receive_card(self.deck.deal())

    def deal_community_cards(self, count):
        """Deal cards to the shared community board."""
        for _ in range(count):
            self.community_cards.append(self.deck.deal())

    # ── BETTING ROUND ────────────────────────────────────────────────────────

    def betting_round(self, round_name, current_bet=0, player_amounts=None, action_order=None):
        """
        Run one full betting round, going around the table until every active
        player has acted and matched the current bet (or folded).

        current_bet:   the amount everyone must match to stay in (0 = free to check)
        player_amounts: chips each player already put in THIS round (used for blinds)
        action_order:  explicit player order — used pre-flop so BB acts last
        """
        print(f"\n  --- {round_name} ---")
        if self.community_cards:
            print(f"  Board: {' '.join(str(c) for c in self.community_cards)}")
        print(f"  Pot: ${self.pot}")

        # Track how much each player has put in during this betting round only
        amount_in = {p.name: (player_amounts or {}).get(p.name, 0) for p in self.players}

        # Use the provided order if given, otherwise default table order.
        # Pre-flop passes an explicit order so the big blind gets to act last.
        base_order = action_order if action_order is not None else self.players
        action_queue = [p for p in base_order if not p.folded]

        while action_queue:
            still_in = [p for p in self.players if not p.folded]
            if len(still_in) <= 1:
                break

            player = action_queue.pop(0)
            if player.folded:
                continue

            to_call   = max(0, current_bet - amount_in[player.name])
            action    = player.decide_action(self.community_cards, current_bet, to_call, self.BIG_BLIND)

            # HmnPlayer may return ("raise", amount); AI returns plain strings
            raise_by = self.BIG_BLIND
            if isinstance(action, tuple):
                action, raise_by = action

            if action == "fold":
                player.folded = True
                print(f"  {player.name} folds.  ({rand_choice(self.FOLD_QUOTES)})")

            elif action == "check":
                print(f"  {player.name} checks.")

            elif action == "call":
                amount = min(to_call, player.chips)
                player.chips        -= amount
                self.pot            += amount
                amount_in[player.name] += amount
                if amount < to_call:  # all-in, couldn't fully match
                    print(f"  {player.name} calls all-in for ${amount}. Pot: ${self.pot}")
                elif amount < current_bet:  # had chips in already (e.g. SB completing to BB)
                    print(f"  {player.name} calls ${current_bet} (adds ${amount}). Pot: ${self.pot}")
                else:
                    print(f"  {player.name} calls ${current_bet}. Pot: ${self.pot}")

            elif action == "raise":
                new_bet    = current_bet + raise_by
                to_put_in  = min(new_bet - amount_in[player.name], player.chips)
                player.chips           -= to_put_in
                self.pot               += to_put_in
                amount_in[player.name] += to_put_in
                current_bet = amount_in[player.name]
                # Everyone still in (except the raiser) must respond
                action_queue = [p for p in self.players if not p.folded and p is not player]
                print(f"  {player.name} raises to ${current_bet}. Pot: ${self.pot}  I'm your huckleberry.")

    # ── SHOWDOWN ─────────────────────────────────────────────────────────────

    def showdown(self):
        """Evaluate all remaining hands and find the winner."""
        print("\n  ===== SHOWDOWN =====")
        print("  'You tell 'em we're comin'... and hell's comin' with us.' — Wyatt Earp")
        print(f"  Final board: {' '.join(str(c) for c in self.community_cards)}")

        active_players = [p for p in self.players if not p.folded]

        for player in active_players:
            score, name       = self.evaluate_hand(player.hand, self.community_cards)
            player.score      = score
            player.hand_name  = name
            player.show_hand()

        # Winner = highest score
        winner = max(active_players, key=lambda p: p.score)
        return winner

    # ── FULL HAND FLOW ────────────────────────────────────────────────────────

    def play_hand(self):
        """Run one complete hand from deal to showdown."""
        # Reset everything for a new hand
        self.community_cards = []
        self.pot             = 0
        self.deck.reset()
        for player in self.players:
            player.clear_hand()

        print("\n" + "="*44)
        print("  NEW HAND")
        print("="*44)

        # Compute seat positions from the dealer button (all indices mod n)
        n   = len(self.players)
        btn = self.btn_idx % n
        sb  = (btn + 1) % n   # small blind: one seat left of button
        bb  = (btn + 2) % n   # big blind:   one seat left of small blind

        # Post blinds
        if n >= 2:
            self.players[sb].chips -= self.SMALL_BLIND
            self.pot               += self.SMALL_BLIND
            self.players[bb].chips -= self.BIG_BLIND
            self.pot               += self.BIG_BLIND
            print(f"  {self.players[sb].name} posts small blind (${self.SMALL_BLIND})")
            print(f"  {self.players[bb].name} posts big blind (${self.BIG_BLIND})")

        # Deal hole cards (2 per player)
        self.deal_hole_cards()

        # Pre-flop action order:
        #   Standard (3+ players): UTG first, then clockwise, SB second-to-last, BB last
        #   Heads-up (2 players):  BTN/SB acts first, BB acts last
        blinds = {
            self.players[sb].name: self.SMALL_BLIND,
            self.players[bb].name: self.BIG_BLIND,
        }
        if n == 2:
            preflop_order = [self.players[btn], self.players[bb]]
        else:
            utg = (bb + 1) % n
            preflop_order = [self.players[(utg + i) % n] for i in range(n)]

        self.betting_round("Pre-Flop", current_bet=self.BIG_BLIND,
                           player_amounts=blinds, action_order=preflop_order)

        # Post-flop action order:
        #   Standard (3+ players): SB first, clockwise, BTN last
        #   Heads-up (2 players):  BB first, BTN/SB last
        if n == 2:
            postflop_order = [self.players[bb], self.players[btn]]
        else:
            postflop_order = [self.players[(sb + i) % n] for i in range(n)]

        active = [p for p in self.players if not p.folded]
        if len(active) == 0:
            print("\n  Everyone folded — hand cancelled.")
            return
        if len(active) == 1:
            winner = active[0]
        else:
            # Flop — 3 community cards face up
            self.deal_community_cards(3)
            self.betting_round("Flop", action_order=postflop_order)
            active = [p for p in self.players if not p.folded]

            if len(active) == 0:
                print("\n  Everyone folded — hand cancelled.")
                return
            if len(active) == 1:
                winner = active[0]
            else:
                # Turn — 1 more card
                self.deal_community_cards(1)
                self.betting_round("Turn", action_order=postflop_order)
                active = [p for p in self.players if not p.folded]

                if len(active) == 0:
                    print("\n  Everyone folded — hand cancelled.")
                    return
                if len(active) == 1:
                    winner = active[0]
                else:
                    # River — final card
                    self.deal_community_cards(1)
                    self.betting_round("River", action_order=postflop_order)
                    active = [p for p in self.players if not p.folded]

                    if len(active) == 0:
                        print("\n  Everyone folded — hand cancelled.")
                        return
                    if len(active) == 1:
                        winner = active[0]
                    else:
                        winner = self.showdown()

        # Award the pot to the winner
        winner.chips += self.pot
        print(f"\n  *** {winner.name} wins the pot of ${self.pot}! ***")
        print(f"  'You're no daisy at all.' — Doc Holliday")
        if winner.hand_name:
            print(f"      (Winning hand: {winner.hand_name})")

    # ── GAME SESSION ──────────────────────────────────────────────────────────

    def play_game(self):
        """Full game session — play hands until someone is broke or player quits."""
        print("")
        print("  ╔══════════════════════════════════════════╗")
        print("  ║        TOMBSTONE TEXAS HOLD'EM           ║")
        print("  ║                                          ║")
        print("  ║   'I have not yet begun to defile        ║")
        print("  ║    myself.' — Doc Holliday               ║")
        print("  ╚══════════════════════════════════════════╝")

        self.setup_players()

        game_on = True
        while game_on:
            self.play_hand()

            # Remove any player who ran out of chips
            broke_players = [p for p in self.players if p.chips <= 0]
            for p in broke_players:
                print(f"\n  {p.name} is cleaned out.")
                print(f"  'It appears the strain was more than he could bear.'")
            self.players = [p for p in self.players if p.chips > 0]

            if len(self.players) == 1:
                print(f"\n  Game over! {self.players[0].name} wins everything!")
                print(f"  'Hell's comin' with me!' — Wyatt Earp")
                game_on = False
                break

            # Advance the dealer button one seat clockwise
            self.btn_idx = (self.btn_idx + 1) % len(self.players)

            # Show chip counts
            print("\n  Chip counts:")
            for p in self.players:
                print(f"    {p.name}: ${p.chips}")

            again = input("\n  Play another hand? (y/n): ").strip().lower()
            if again not in ["y", "yes"]:
                game_on = False
