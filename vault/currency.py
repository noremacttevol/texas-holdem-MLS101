# currency.py
# Models poker chips as an in-game currency.
# A "class" is a blueprint. You write it once, then you can make as many
# objects from it as you want. Here the blueprint is called Currency.
# Every chip stack in the game will be built from this blueprint.

class Currency:

    # This is a "class variable" — it lives on the class itself, not on any
    # one chip stack. Every Currency object shares this same exchange rate.
    # If you change it here, it changes for everything at once.
    CHIPS_PER_DOLLAR = 10   # 1 USD = 10 chips

    # ── The Big 3 ─────────────────────────────────────────────────────────────
    # "The Big 3" are the three special methods every class should have.
    # They control: (1) how the object is created, (2) how it looks when printed,
    # and (3) how it looks when Python itself displays it internally.

    def __init__(self, amount=0):
        # __init__ runs automatically the moment you do Currency(1000).
        # "self" always refers to the specific object being created right now —
        # not the class, but the individual chip stack.
        # self.amount stores the chip count inside that object.
        # int() forces it to a whole number because chips can't be split into fractions.
        self.amount = int(amount)

    def __repr__(self):
        # __repr__ controls what Python shows when it displays the object anywhere —
        # inside a list, in the console, wherever. This returns the string "1000 chips".
        # The f"" at the start means it's an f-string: Python fills in {self.amount}
        # with the actual number before returning the string.
        return f"{self.amount} chips"

    def __str__(self):
        # __str__ is what print() calls. Here we just point it at __repr__
        # so both give the same result. No need to write the same thing twice.
        return self.__repr__()

    # ── Arithmetic ────────────────────────────────────────────────────────────
    # These "dunder" (double underscore) methods teach Python what to do when
    # you use math symbols like *, /, +=, -= on a Currency object.
    # Without these, Python would just throw an error.

    def __mul__(self, other):
        # __mul__ handles the * symbol. "other" is whatever is on the right side.
        # So stack * 2 means: self = stack, other = 2.
        # It returns a brand new Currency object with the multiplied amount.
        return Currency(self.amount * other)

    def __truediv__(self, other):
        # __truediv__ handles the / symbol (regular division, not floor division).
        # int() chops off any decimal because chips are whole numbers.
        # Also returns a new Currency object.
        return Currency(int(self.amount / other))

    def __iadd__(self, other):
        # __iadd__ handles +=. The "i" stands for "in-place" —
        # meaning it changes the existing object instead of making a new one.
        # isinstance() checks what type "other" is before doing the math.
        # This lets it handle both: stack += 500 (plain number)
        # and stack += Currency(500) (another chip stack).
        if isinstance(other, Currency):
            self.amount += other.amount   # pull the number out of the other Currency
        else:
            self.amount += int(other)     # it's already a plain number, just add it
        return self   # in-place operators MUST return self — that's a Python rule

    def __isub__(self, other):
        # __isub__ handles -=. Same exact logic as __iadd__ but subtracts.
        # The isinstance check works the same way.
        if isinstance(other, Currency):
            self.amount -= other.amount
        else:
            self.amount -= int(other)
        return self   # must return self, same rule as __iadd__

    # ── Comparison ────────────────────────────────────────────────────────────
    # These teach Python what to do when you compare two Currency objects.
    # Without them, stack >= pot would either error or compare memory addresses
    # instead of chip counts, which would be wrong.

    def __le__(self, other):
        # __le__ handles <=  (less than or equal to).
        # Again, isinstance checks if we're comparing two chip stacks or
        # a chip stack against a plain number. Both cases work.
        # Returns True or False — that's all a comparison ever does.
        if isinstance(other, Currency):
            return self.amount <= other.amount
        return self.amount <= other

    def __ge__(self, other):
        # __ge__ handles >= (greater than or equal to). Same pattern as __le__.
        if isinstance(other, Currency):
            return self.amount >= other.amount
        return self.amount >= other

    # ── Type Conversion ───────────────────────────────────────────────────────
    # These let you pull the raw number out of a Currency object when you need it
    # as a plain Python int or float instead of a "chips" object.

    def __int__(self):
        # __int__ runs when you do int(stack). Returns the chip count as a plain integer.
        # Useful when another part of the program needs a raw number, not a Currency object.
        return int(self.amount)

    def __float__(self):
        # __float__ runs when you do float(stack). Same idea but returns 1300.0 instead of 1300.
        # Some math operations require a float, so this makes the object compatible with those.
        return float(self.amount)

    # ── Custom Methods ────────────────────────────────────────────────────────
    # Everything below here is not a special Python method — these are methods
    # we invented ourselves because they make sense for a chip stack.

    def convert(self, to="usd"):
        # This method converts between chips and dollars using CHIPS_PER_DOLLAR.
        # "to" is a parameter with a default value of "usd" — if you don't pass
        # anything, it assumes you want dollars.
        # The if/elif checks which direction you want and does the math.
        # raise ValueError is how you make Python throw a helpful error message
        # if someone passes in something unexpected like convert("yen").
        if to == "usd":
            return round(self.amount / self.CHIPS_PER_DOLLAR, 2)   # chips → dollars
        elif to == "chips":
            return Currency(self.amount * self.CHIPS_PER_DOLLAR)   # dollars → chips
        raise ValueError(f"Unknown target '{to}' — use 'usd' or 'chips'.")

    def is_broke(self):
        # A plain method we added ourselves. Checks if the chip count hit zero or below.
        # Returns True or False. Short, readable, and useful in game logic.
        return self.amount <= 0

    def split(self, ways):
        # Splits the pot evenly between however many winners there are.
        # "each" is how many chips every winner gets (whole number, extras dropped).
        # The list comprehension [ ... for _ in range(ways) ] is a compact way
        # to build a list. It runs "Currency(each)" once per winner and collects
        # all the results into a list. The _ just means "I don't need to name this loop variable."
        each = int(self.amount / ways)
        return [Currency(each) for _ in range(ways)]


# ── Demo — run this file directly to test everything ─────────────────────────
# This block only runs if you execute THIS file directly (python currency.py).
# If another file imports Currency, this block is skipped automatically.
# That's what "if __name__ == '__main__'" does — it's a gate.

if __name__ == "__main__":
    stack = Currency(1000)
    print(stack)                        # 1000 chips
    print(repr(stack))                  # 1000 chips

    # arithmetic
    print(stack * 2)                    # 2000 chips
    print(stack / 4)                    # 250 chips

    stack += 500
    print(stack)                        # 1500 chips

    stack -= 200
    print(stack)                        # 1300 chips

    # comparison
    pot = Currency(800)
    print(stack >= pot)                 # True
    print(stack <= pot)                 # False

    # type conversion
    print(int(stack))                   # 1300
    print(float(stack))                 # 1300.0

    # convert
    print(stack.convert("usd"))         # 130.0
    buy_in = Currency(50)
    print(buy_in.convert("chips"))      # 500 chips

    # is_broke
    print(Currency(0).is_broke())       # True
    print(stack.is_broke())             # False

    # split
    tied_pot = Currency(900)
    shares = tied_pot.split(3)
    print(shares)                       # [300 chips, 300 chips, 300 chips]
