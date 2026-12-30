# qec-baselines

Simulations of two quantum error-correcting codes, built to answer one question: when does adding more qubits make a logical qubit more reliable?

I simulate the repetition code and the surface code with [Stim](https://github.com/quantumlib/Stim), decode them with [PyMatching](https://github.com/oscarhiggott/PyMatching), and estimate the error threshold of each one under a noise model based on superconducting hardware.

## Results

| Code | Estimated threshold (SI1000 noise) |
|---|---|
| Repetition code | about 3% |
| Surface code | about 0.5% |

Below the threshold, a larger code fails less often. Above it, a larger code fails more often, because the extra qubits and gates add errors faster than the decoder can correct them.

### Repetition code

![Repetition code threshold](threshold.png)

### Surface code

![Surface code threshold](surface_threshold.png)

Logical error rates for the surface code from one run (100,000 shots per point):

| p | d = 3 | d = 5 | d = 7 |
|---|---|---|---|
| 0.1% | 0.277% | 0.060% | 0.008% |
| 0.4% | 3.87% | 3.28% | 2.62% |
| 0.6% | 7.82% | 9.09% | 9.84% |

At p = 0.1%, going from distance 3 to distance 7 cuts the logical error rate by a factor of about 30. At p = 0.6%, the order reverses.

## Background

**Repetition code.** Stores one logical bit across d data qubits. Check qubits between them measure whether neighbors agree, without revealing the stored value. It only protects against bit flips.

**Surface code.** Arranges d × d data qubits on a grid with two kinds of checks. Z checks detect bit flips and X checks detect phase flips. It uses 2d² − 1 qubits, so 17 at distance 3 and 97 at distance 7.

**Distance (d).** The minimum number of errors that can cause an undetected logical error. A distance-d code can correct any (d − 1) / 2 errors.

## How it works

Each experiment stores a logical 0 and checks whether it survives:

1. **Circuit:** Stim generates a noiseless memory experiment with d rounds of checks.
2. **Noise:** `add_si1000_noise` inserts errors after or before each operation, depending on its type.
3. **Sampling:** Stim runs the circuit many times and records the detectors, which fire when a check result changes unexpectedly between rounds.
4. **Decoding:** PyMatching finds a likely set of errors that explains the detectors, using minimum-weight perfect matching, and predicts whether the logical bit flipped.
5. **Scoring:** the logical error rate is the fraction of shots where that prediction is wrong.

## Noise model

SI1000 is a superconducting-inspired noise model from [Gidney, Newman, Fowler and Broughton (2021)](https://arxiv.org/abs/2108.10457). Every rate is set relative to the two-qubit gate error rate p.

| Operation | Error rate |
|---|---|
| Two-qubit gate | p |
| One-qubit gate | p / 10 |
| Measurement | 5p |
| Reset | 2p |
| Idle during measurement or reset | 2p |
| Idle otherwise | p / 10 |

## Files

| File | What it does |
|---|---|
| `first_experiment.py` | Repetition code with the same error rate for every noisy operation |
| `si1000_experiment.py` | Adds the SI1000 noise model |
| `threshold_sweep.py` | Repetition code threshold plot |
| `surface_code_sweep.py` | Surface code threshold plot and CSV results |

## Running it

```bash
python -m venv .venv
source .venv/bin/activate
pip install stim pymatching numpy matplotlib
python threshold_sweep.py
python surface_code_sweep.py
```

The sweeps are random, so the numbers change slightly from run to run.

## Limitations

- Everything is simulated. None of these results come from a real quantum processor.
- I only test memory in the Z basis, which measures logical bit flips.
- Logical error rates are for a full experiment of d rounds, not per round.
- The circuits use CX gates, while SI1000 was defined for hardware whose native two-qubit gate is CZ.
- The thresholds are read from where the curves cross at small distances, so they are estimates. The lowest error rates come from very few failures (about 8 in 100,000 shots for d = 7 at p = 0.1%).

