## Shor's Algorithm
The next algorithm i want to create is shors algorithm i know almost little to nothing about what it is so here is my learning notes, and also my goal is to essentially be able to write a blog that can be used to learn about it to.

# Quantum Phase Estimation
(Article one - https://pennylane.ai/demos/tutorial_qpe)
To be unitairy means that the value either rotates or reflectes a matrice without stretching, shrinking or warping them. It essentially is meant to preserve the original elements of the matrix while displaying them
differently. Its very similiar to a differntial or integral in that it preserves an underlying element while on the outside the display is vastly different.

Given an equation where a specefic quantum state multiplied by a unitairy operator results in a product of an eigenvalue in a defined phase. The goal of the quantum circuit is to solve for the phase the eigen val is in

The phase is a measurement of the angle of the eigenvalue so it can be represented by '2(pie)(theta)'

Theta during programing is represented via bit values (I plan to read another article on this)

From here we take a quantum fourier tranformation:

First we must apply a haddamar gate to each estimated quibit 
Then apply the controlled sequence which is essentially a simplified fourier transformation:
    e^(2(pie)(i)(theta)(k))

And lasty we apply an inverse fourier transformation

___
So for each input and output quibit we calculate an angle by which to rotate the amplitude by this in practice looks similiar to this:
num_q = 2
N = 2 ^ num_q
N = 4
M = [a0, a1, a2, a3]
j = 0, k= 0 -> ang = e^(2(pi)*0*0 / 4) -> a0 * ang / sqrt(4)
which is repeated for each N twice
