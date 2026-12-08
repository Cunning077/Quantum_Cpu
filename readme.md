# Quantum CPU - Grovers Algorithm

    an emulator/simulator for a 30 quibit quantum cpu, currently configured to run grovers algorithm and Shor's algorithm .

![GUI Interface](assets/image2.png)

## Features
- 2 Quantum Algorithms
- GUI Interface
- Lesson For Each Algorithm
- Multiple Gates and QFT

## Grovers Algorithm
Quantum computing is an infant subject that still is growing and devoping and one of the most basic algorithms in computing is the grover algorithm. It works by finding a index from a target of a list, it makes use of an oracle function which essentially just marks the amplitude to track. This in practice doesnt actually necessarly find it itself or solve something but instead makes use of gates to show how a value can be marked which can later solve problems. One thing to note is that grovers algorithm scales with paramaters, however due to a simulator running on computer hardware, scaling isnt possible, so in most cases it is simply faster to use a classical algorithm then Grovers.

![Grover Algorithm](assets/image1.jpeg)

## Shor's Algorithm
Shors algorithm is a mathematical procedure that can find the factor of a composite number faster than a classical search algorithm. On a computer it operates at a similiar speed but theoretically will operate faster on bigger numbers. Shors works by encoding a phase into the amplitudes which can be extracted to find the a factor of the number. Due to shors mathematic makeup it isnt as impacted by a vast number of qubits so it can reliably factor larger numbers.

## Why This
I built this project during crescent ysws mainly because it gave me a emulator card, which at first i was just gonna do a computer cpu but thats boring and ive always been interested in quantum mechanics since AP phys c, so i though why not give it a try. I started by learning the basic gates which werent to difficult until i got the the multi gate functions i struggled finding a efficient way to implement them without costing alot of memory and resources. All in tho this project has been fun and ive gotten very good at this form of math.


## How to use

1. Requirements
    - git
    - python

2. Clone repo
    run this to clone repo into a folder:
         ` git clone https://github.com/Cunning077/Quantum_Cpu.git`

3. Install dependencies

	create a venv environment and then open it
		` python3 -m venv .venv` 
		`source .venv/bin/activate` 

	This will install the necessary dependencies to run the bot
		`pip install -r requirements.txt`

4. Run the program
    Use the command:
    	` python app.py` 

## Other methods
Under the releases page (https://github.com/Cunning077/Quantum_Cpu/releases/tag/QuantEm_V1.1_L) you can download an executable file which will run the program. 







