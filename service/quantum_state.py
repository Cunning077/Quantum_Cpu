import numpy as np
import service.memory_d as Mem
import math
from fractions import Fraction

class QuantumState:
    def __init__(self, num_q):
        self.num_q = num_q
        self.num_states = 2 ** num_q

        self.state = np.zeros(self.num_states, dtype=complex)
        self.state[0] = 1 

    def __str__(self):
        return str(self.state)


class QuantumWire:
    def __init__(self, num_q):
        self.num_q = num_q
        self.state = QuantumState(num_q)

    def calc_prob(self):
        self.prob = np.abs(self.state.state) ** 2
        return self.prob

    def measure(self):
        prob = self.calc_prob() #saved as local to represent its current measured val
        results = np.random.choice(len(self.state.state), p=prob)
        self.state.state[:] = 0
        self.state.state[results] = 1
        return format(results, f"0{self.num_q}b")

    def measure_phase(self, cq):
        state = self.state.state
        probs = np.abs(state) ** 2
        probs = probs.reshape(2 ** cq, -1)
        c_probs = probs.sum(axis=1)
        c_probs /= c_probs.sum()
        measured = np.random.choice(
            2 ** cq,
            p=c_probs
        )
        return measured / (2 ** cq)

    def h_gate(self, qubit):
        if 1 <= qubit <= self.num_q:
            H = np.array([[1, 1],[1,-1]]) / np.sqrt(2)
            rs = self.apply_gates(H, qubit)
            return rs
    def not_gate(self, qubit):
        if 1 <= qubit <= self.num_q:
            X = np.array([[0, 1],[1,0]])
            rs = self.apply_gates(X, qubit)
            return rs

    def z_gate(self, qubit):
        if 1 <= qubit <= self.num_q:
            Z = np.array([[0,1], [1,0]])
            rs = self.apply_gates(Z, qubit)
            return rs

    def y_gate(self, qubit):
        if 1 <= qubit <= self.num_q:
            Y = np.array([[0,-1j],[1j,0]])
            rs = self.apply_gates(Y, qubit)
            return rs

    def cnot_gate(self, control, target):
        state = self.state.state
        tensor = state.reshape((2,) * self.num_q)
        control_axis = control - 1
        target_axis = target - 1
        index_0 = [slice(None)] * self.num_q
        index_1 = [slice(None)] * self.num_q
        index_0[control_axis] = 1
        index_1[control_axis] = 1
        index_0[target_axis] = 0
        index_1[target_axis] = 1
        a = tensor[tuple(index_0)]
        b = tensor[tuple(index_1)]
        temp = a.copy()
        a[:] = b
        b[:] = temp

    def swap_gate(self, q1, q2):
        if q1 == q2:
            return
        state = self.state.state
        tensor = state.reshape((2,) * self.num_q)
        swapped = np.swapaxes(tensor, q1 - 1, q2 - 1)
        state[:] = swapped.reshape(-1)

        
    def oracle(self, target):
        self.state.state[target - 1] *= -1

    def cz_gate(self, control, target):
        for i, amp in enumerate(self.state.state):
            bit = format(i, f"0{self.num_q}b")
            if int(bit[control - 1]) == 1 and int(bit[target - 1]) == 1:
                self.state.state *= -1
    
    def tCZ_gate(self):
        t_mask = (2 ** (self.num_q)) - 1
        self.state.state[t_mask] *= -1

    def apply_gates(self, g, qubit):        
        self.state.state = self.single_gate_kron(self.state.state, g, self.num_q, qubit)
        return self.state.state

    def single_gate_kron(self, state, g, num_q, qubit):
        state_tensor = state.reshape((2,) * num_q)

        axis = qubit - 1
        state_tensor = np.moveaxis(state_tensor, axis, 0)
        shape = state_tensor.shape
        pairs = state_tensor.reshape(2, -1)
        updated = g @ pairs
        updated = updated.reshape(shape)
        updated = np.moveaxis(updated, 0, axis)
        return updated.reshape(-1)

    def h_all(self):
        state = self.state.state
        inv_sqrt = 1 / np.sqrt(2)

        for quibit in range(self.num_q):
            stride = 1 << quibit
            blocks = state.reshape(-1, 2, stride)
            a = blocks[:, 0, :].copy()
            b = blocks[:, 1, :].copy()
            blocks[:, 0, :] = (a + b) * inv_sqrt
            blocks[:, 1, :] = (a - b) * inv_sqrt
    
    def not_all(self):
        state = self.state.state
        for quibit in range(self.num_q):
            stride = 1 << quibit
            blocks = state.reshape(-1, 2, stride)
            a = blocks[:, 0, :]
            b = blocks[:, 1, :]
            temp = a.copy()
            a[:] = b
            b[:] = temp
            

    def diffusion(self):
        self.h_all()
        self.not_all()
        self.tCZ_gate()
        self.not_all()
        self.h_all()

    def qft(self):
        state = self.state.state
        n = 2 ** self.num_q
        new_state = np.zeros(n, dtype=complex)
        for k in range(n):
            total = 0j
            for j in range(n):
                theta = 2 * np.pi * j * k / n
                phase = np.exp(1j * theta)
                total += state[j] * phase

            new_state[k] = total / np.sqrt(n)
        self.state.state = new_state

    def controlled_phase(self, control, target, theta):
        state = self.state.state
        tensor = state.reshape((2,) * self.num_q)
        indices = [slice(None)] * self.num_q
        indices[control - 1] = 1
        indices[target - 1] = 1
        tensor[tuple(indices)] *= np.exp(1j * theta)

    def optimized_qft(self):
        n = self.num_q

        for target in range(1, n+1):
            self.h_gate(target)
            for control in range(target + 1, n + 1):
                theta = np.pi / (2 ** (control - target))
                self.controlled_phase(control, target, theta)

        for i in range(1, self.num_q // 2 + 1):
            self.swap_gate(i, self.num_q - i + 1)

    def inverse_qft(self, r1, r2):
        n = r2 - r1 + 1
        for i in range(n // 2):
            self.swap_gate(r1 + i, r2 - i)

        for target in range(r2, r1 - 1, -1):
            for control in range(r2, target, -1):
                theta = -np.pi / (2 ** (control - target))
                self.controlled_phase(control, target, theta)
            self.h_gate(target)

    def phase_encoding(self, phi):
        k = np.arange(2 ** self.num_q)
        self.state.state = (np.exp(2j * np.pi * k * phi) / np.sqrt(2 ** self.num_q))

    def controlled_unitary(self, control, target, U):
        U = np.asarray(U, dtype=complex)
        state = self.state.state
        tensor = state.reshape((2, ) * self.num_q)
        indices = [slice(None)] * self.num_q
        indices[control - 1] = 1
        controlled_slice = tensor[tuple(indices)]
        target_axis = target - 1
        if target > control:
            target_axis -= 1
        moved = np.moveaxis(controlled_slice, target_axis, 0)
        a = moved[0].copy()
        b = moved[1].copy()
        moved[0] = U[0, 0] * a + U[0, 1] * b
        moved[1] = U[1, 0] * a + U[1, 1] * b

    def modular_multiplicity(self, a, N):
        if math.gcd(1, N) != 1:
            raise ValueError("A and N arent coprime")
        state = self.state.state
        new_state = np.zeros_like(state)
        for y in range(2 ** self.num_q):
            if y < N:
                new_y = (a * y) % N
            else:
                new_y = y
            new_state[new_y] = state[y]
        self.state.state = new_state

    def controlled_multiplicity(self, control, target_start, target_end, a, N):
        len_range = target_end - target_start + 1
        a = a % N
        state = self.state.state
        tensor = state.reshape((2, ) * self.num_q)
        indices = [slice(None)] * self.num_q
        indices[control - 1] = 1
        control_slice = tensor[tuple(indices)]
        target_axes = [
        q - 1 - (1 if q > control else 0)
        for q in range(target_start, target_end + 1)
        ]
        moved = np.moveaxis(control_slice, target_axes, list(range(len_range)))
        matrix = moved.reshape(2 ** len_range, -1).copy()
        permutation = np.arange(2 ** len_range)
        for y in range(N):
            permutation[y] = (a * y) % N
        result = np.empty_like(matrix)
        result[permutation, :] = matrix
        moved[...] = result.reshape(moved.shape)

    def recover_fraction(self, phase, N):
        fraction = Fraction(phase).limit_denominator(N)
        num = fraction.numerator
        den = fraction.denominator
        return num, den

    def verify_period(self, a, N, r):
        if r <= 0:
            return False
        return pow(a, r, N) == 1

    def recover_period(self, a, N, phase):
        if phase == 0:
            return None
        num, den = self.recover_fraction(phase, N)
        for multiple in range(1, N + 1):
            r = den * multiple
            if r >= N:
                break
            if self.verify_period(a, N, r):
                return r
        return None

    def extract_factors(self, a, N, r):
        if r is None or r % 2 != 0:
            return None
        x = pow(a, r // 2, N)
        if x == N - 1:
            return None
        p = math.gcd(x - 1, N)
        q = math.gcd(x + 1, N)
        for factor in (p, q):
            if 1 < factor < N:
                return factor, N // factor

        return None


