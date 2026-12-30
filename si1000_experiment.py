import stim
import pymatching
import numpy as np

TWO_QUBIT_GATES = {"CX", "CNOT", "CZ"}
ONE_QUBIT_GATES = {"H", "S", "S_DAG", "X", "Y", "Z", "SQRT_X", "SQRT_X_DAG"}


def add_si1000_noise(circuit, p, num_qubits=None):
    """Return a copy of a noiseless circuit with SI1000 noise added."""
    if num_qubits is None:
        num_qubits = circuit.num_qubits
    all_qubits = set(range(num_qubits))
    noisy = stim.Circuit()
    moment = []

    def flush(moment):
        touched = set()
        slow_moment = False
        for inst in moment:
            name = inst.name
            qubits = [t.value for t in inst.targets_copy() if t.is_qubit_target]
            if name in TWO_QUBIT_GATES:
                noisy.append(inst)
                noisy.append("DEPOLARIZE2", qubits, p)
            elif name in ONE_QUBIT_GATES:
                noisy.append(inst)
                noisy.append("DEPOLARIZE1", qubits, p / 10)
            elif name in ("M", "MZ"):
                noisy.append("X_ERROR", qubits, 5 * p)
                noisy.append(inst)
                slow_moment = True
            elif name in ("MR", "MRZ"):
                noisy.append("X_ERROR", qubits, 5 * p)
                noisy.append(inst)
                noisy.append("X_ERROR", qubits, 2 * p)
                slow_moment = True
            elif name in ("R", "RZ"):
                noisy.append(inst)
                noisy.append("X_ERROR", qubits, 2 * p)
                slow_moment = True
            else:
                noisy.append(inst)
            touched.update(qubits)
        idle = sorted(all_qubits - touched)
        if idle and touched:
            idle_p = 2 * p if slow_moment else p / 10
            noisy.append("DEPOLARIZE1", idle, idle_p)

    for inst in circuit:
        if isinstance(inst, stim.CircuitRepeatBlock):
            flush(moment)
            moment = []
            body = add_si1000_noise(inst.body_copy(), p, num_qubits)
            noisy.append(stim.CircuitRepeatBlock(inst.repeat_count, body))
        elif inst.name == "TICK":
            flush(moment)
            moment = []
            noisy.append("TICK")
        else:
            moment.append(inst)
    flush(moment)
    return noisy


if __name__ == "__main__":
    shots = 100_000
    p = 0.01

    for d in [3, 5, 7]:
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
        print(f"distance {d}: {num_errors} errors out of {shots}, rate = {num_errors / shots:.5f}")