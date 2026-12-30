import csv

import matplotlib.pyplot as plt
import numpy as np
import pymatching
import stim

from si1000_experiment import add_si1000_noise

shots = 100_000
distances = [3, 5, 7]
noise_levels = [0.001, 0.002, 0.003, 0.004, 0.006, 0.008]


def logical_error_rate(d, p):
    clean = stim.Circuit.generated(
        "surface_code:rotated_memory_z", distance=d, rounds=d
    )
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


if __name__ == "__main__":
    rows = []
    for d in distances:
        rates = []
        for p in noise_levels:
            rate = logical_error_rate(d, p)
            rates.append(rate)
            rows.append([d, p, shots, rate])
            print(f"d = {d}, p = {p}: logical error rate = {rate:.5f}")
        plt.plot(noise_levels, rates, marker="o", label=f"d = {d}")

    with open("surface_code_results.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["distance", "p", "shots", "logical_error_rate"])
        writer.writerows(rows)

    plt.xscale("log")
    plt.yscale("log")
    plt.xlabel("Physical error rate p")
    plt.ylabel("Logical error rate")
    plt.title("Surface code threshold (SI1000 noise)")
    plt.legend()
    plt.grid(True, which="both", alpha=0.3)
    plt.savefig("surface_threshold.png", dpi=150)
    plt.show()