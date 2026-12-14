# Roll Language
The language serves tabletop game players and designers who want to script rolls without having to do the math by hand.

Dice rolls are built in value along with tabletop modifiers. Scripts can set seed options to always produce the same rolls for testing.

## Installation

```bash
pip install git+https://github.com/ethanshrimpling/roll
```

## First program

```
seed 42;

fun attack(bonus) {
  return roll 1d20 + bonus;
}

let strength = roll 4d6 keep highest 3;
print "strength: " + strength;
print "attack roll: " + attack(5);
print "saving throw with advantage: " + roll 1d20 advantage;
```

Save as first.lang and run it with `roll first.lang`:

```
strength: 13
attack roll: 14
saving throw with advantage: 8
```

Or start the REPL with `roll` and type `print roll 2d6;`.

---

## CI Badge
![Tests](https://github.com/ethanshrimpling/roll/actions/workflows/test.yml/badge.svg)

## Documentation
[Language Reference](docs/reference.md)

[SEMANTICS.md](SEMANTICS.md)

[Sample Program Suite](samples/)

## Credits
Ethan Shrimpling