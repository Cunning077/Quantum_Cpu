from service.quantum_state import QuantumWire
import service.helper as helper
import service.memory_d as Mem
import math
import numpy as np
from time import perf_counter

def bell_state():
    circuit = QuantumWire(2) #init a 2 quibit circuit
    circuit.h_gate(1) #apply a h-gate to quibit 1
    circuit.cnot_gate(1, 2) #apply a cnot gate, c=1, t=2
    result = circuit.measure() #measure each quibits state
    print(result)

def GHZ_gate():
    circuit = QuantumWire(3)
    circuit.h_gate(1)
    circuit.cnot_gate(1, 2)
    circuit.cnot_gate(1, 3)
    result = circuit.measure()
    print(result)

def grovers_algorithm(num_q, target):
    circuit = QuantumWire(num_q)
    for i in range(1, num_q + 1):

        circuit.h_gate(i)

    iterations = int((math.pi / 4) * math.sqrt(2 ** num_q))
    for i in range(int(iterations)):
        circuit.oracle(target)
        circuit.diffusion()

    result = circuit.measure()
    return result

def quantum_fourier_transformation(num_q):
    circuit = QuantumWire(num_q)
    circuit.optimized_qft()
    state = circuit.state.state
    print(state)
    result = circuit.measure()
    return result

def inverse_qft_tester(num_q, phase):
    circuit = QuantumWire(num_q)
    n = 2 ** num_q
    circuit.phase_encoding(phase)
    circuit.inverse_qft()
    calc_phase = circuit.measure_phase()
    return calc_phase

def quantum_phase_estimation(num_q):
    U = np.array([
        [1,0],
        [0, 1j]
        ], dtype=complex
    )
    circuit = QuantumWire(num_q + 1)
    print(circuit.state.state)
    circuit.not_gate(num_q + 1)
    print(circuit.state.state)
    for q in range(1, num_q + 1):
        circuit.h_gate(q)

    for q in range(1, num_q + 1):
        power = 2 ** (num_q - q)
        circuit.controlled_unitary(q, num_q + 1, np.linalg.matrix_power(U, power))
    print(circuit.state.state)
    circuit.inverse_qft(1, num_q)
    return circuit.measure_phase(num_q)

def modular_multiplicity_test(num_q):
    circuit = QuantumWire(num_q)
    circuit.not_gate(num_q)
    circuit.modular_multiplicity(2, 15)
    for i in range(6):
        print(np.argmax(np.abs(circuit.state.state) ** 2))
        circuit.modular_multiplicity(2, 15)

def qpe_controlled_multiplicity(num_q):
    circuit = QuantumWire(num_q)
    circuit.not_gate(1)
    circuit.not_gate(num_q)
    circuit.controlled_multiplicity(1, 2, num_q, 2, 15) 
    print(np.argmax(np.abs(circuit.state.state) ** 2))

def shors_algorithm(counting_q, N, a, target):
    circuit = QuantumWire(counting_q + target)
    circuit.not_gate(counting_q + target)
    for q in range(1, counting_q + 1):
        circuit.h_gate(q)
    print(circuit.state.state)
    for q in range(1, counting_q + 1):
        power = 2 ** (counting_q - q)
        multiple = pow(a, power, N)
        circuit.controlled_multiplicity(q, counting_q + 1, counting_q + target, multiple, N)
    circuit.inverse_qft(1, counting_q)
    phase = circuit.measure_phase(counting_q) 
    period = circuit.recover_period(a, N, phase)
    factors = circuit.extract_factors(a, N, period)
    return factors

class GroversAlg:
    def __init__(self, num_q, target):
        self.circuit = QuantumWire(num_q)
        self.num_q = num_q
        self.target_index = target
        self.iterations = int((math.pi / 4) * math.sqrt(2 ** num_q))

    def return_iterations(self):
        return self.iterations

    def return_state(self):
        return self.circuit.state.state

    def superposition(self):
        for i in range(1, self.num_q + 1):
            self.circuit.h_gate(i)

    def one_step_oracle(self):
        self.circuit.oracle(self.target_index)

    def one_step_diffusion(self):
        self.circuit.diffusion()

    def return_measurement(self):
        result = self.circuit.measure()
        return result

class ShorsAlg:
    def __init__(self, counting_q, N, target):
        self.counting_q = counting_q
        self.target = target
        self.N = N
        self.circuit = QuantumWire(counting_q + target)

    def choose_a(self):
        a, gcd = helper.choose_a(self.N)
        self.a = a

    def return_state(self):
        return self.circuit.state.state

    def not_gate(self):
        self.circuit.not_gate(self.counting_q + self.target)
    
    def superposition(self):
        for q in range(1, self.counting_q + 1):
            self.circuit.h_gate(q)

    def apply_controlled_multiplicity(self):
        for q in range(1, self.counting_q + 1):
            power = 2 ** (self.counting_q - q)
            multiple = pow(self.a, power, self.N)
            self.circuit.controlled_multiplicity(
                q, self.counting_q + 1, self.counting_q + self.target, multiple, self.N
            )

    def apply_inverse_qft(self):
        self.circuit.inverse_qft(1, self.counting_q)

    def measurement(self):
        phase = self.circuit.measure_phase(self.counting_q)
        period = self.circuit.recover_period(self.a, self.N, phase)
        factors = self.circuit.extract_factors(self.a, self.N, period)
        return factors

    def reset_state(self):
        self.circuit.state.state.fill(0)
        self.circuit.state.state[0] = 1.0



