import stim
import pymatching
import numpy as np
import matplotlib.pyplot as plt
from si1000_experiment import add_si1000_noise

shots = 20_000
distances = [3, 5, 7]
noise_levels = [0.005, 0.01, 0.02, 0.03, 0.04, 0.06]


def logical_error_rate(d, p):
    clean = stim.Circuit.generated("repetition_code:memory", distance=d, rounds=d)
    circuit = add_si1000_noise(clean, p)
    sampler = circuit.compile_detector_sampler()
    detection_events, observable_flips = sampler.sample(
        shots=shots, separate_observables=True
    )
    dem = circuit.detector_error_model(decompose_errors=True)
    matcher = pymatching.Matching.from_detector_error_model(dem)
    predictions = matcher.decode_batch(detection_events)
    num_errors = np.sum(np.any(predictions != observable_flips, axis=1))
    return num_errors / shots


for d in distances:
    rates = []
    for p in noise_levels:
        rate = logical_error_rate(d, p)
        rates.append(rate)
        print(f"d = {d}, p = {p}: logical error rate = {rate:.4f}")
    plt.plot(noise_levels, rates, marker="o", label=f"d = {d}")

plt.xscale("log")
plt.yscale("log")
plt.xlabel("Physical error rate p")
plt.ylabel("Logical error rate")
plt.title("Repetition code threshold (SI1000 noise)")
plt.legend()
plt.grid(True, which="both", alpha=0.3)
plt.savefig("threshold.png", dpi=150)
plt.show()