import stim
import pymatching
import numpy as np

shots = 100_000
noise = 0.05

for d in [3, 5, 7]:
    circuit = stim.Circuit.generated(
        "repetition_code:memory",
        distance=d,
        rounds=d,
        after_clifford_depolarization=noise,
        before_measure_flip_probability=noise,
    )
    sampler = circuit.compile_detector_sampler()
    detection_events, observable_flips = sampler.sample(
        shots=shots, separate_observables=True
    )
    dem = circuit.detector_error_model(decompose_errors=True)
    matcher = pymatching.Matching.from_detector_error_model(dem)
    predictions = matcher.decode_batch(detection_events)
    num_errors = np.sum(np.any(predictions != observable_flips, axis=1))
    print(f"distance {d}: {num_errors} errors out of {shots}, rate = {num_errors / shots:.5f}")