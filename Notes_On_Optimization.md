## Notes on optimization
This is my second iteration of the quantum cpu and the first thing i wanted to do before expanding it is
to optimize the gates and reduce computational time.

# Cnot Gate
To understand fully how the cnot gate works i would recomend reading my notes on it which can be found
in program_notes.md. For a brief summary a cnot essentially is like a classical not gate in which it 
changes the state or bit of something in regard to the control state. In the simulation to accomplish this
previously i would create a new empty state that is the same size as the original and then for each bit
of the original wire i would iterate over it checking wether the amplitudes equated to 1 if it did i would then change the index of it to be its partner pair essentially flipping the state weights. Its very similiar to an inverse operation. This as you can assume is both memory heavy and requires alot of process. So the goal is to develop a method that would apply the gate to the original state, while only looking at the target and control. 

To start we create a second mention of the state what this does is ease and reduce characters in code
it doesnt create a second array.

From here we make use of the tensors module in numpy, this allows us to create a version where each index
or quibit can be accessed without having to tierate over each one

now we want to essentially create a key that the program can use to identify which specific bits we want
to flip to do so we first create two sample arrays that would match the array we want, we make use of the
'slice(none)' func which is the equivalent of the : operation which represent any index. With the new
empty arrays the memory allocation is minimal regardless of how many quibits is defined. 

Now i need to mark the actual rules of the cnot gate which relies on the control being 1 so i simply set
the new indexes to have the control axis be 1. for the target it doesnt matter what the qubit is, so 
regardles if its 1 or 0 i still would consider it and flip it which is why their is two indexes, one is
for the case in which the target is 0 and the other is 1. In numpy when using a list as a index on an array it only looks at the first axis so we simply cast both indexes at tuples for indexing

The last bit is fairly simple since i already have pulled the quibit i want to switch and its amps now i
just want to swap them to do so i create a temp copy of the first one and then swap it and set the second
pair as the first

This in turn both reduces memory and computational effort hopefully speeding up time

# Applying Gates
During diffusion a specified gate is applied to each quibit this obviously scales as a for loop is used,
so the size is defined as 2^n where n=# of quibits. I believe if i eliminate the for loop i can reduce
time so this is the next optimization

before hand i would find a mask for either a target or control by manipulating the bit 1 using '<</>>'.
This would shift the 1 n to the left or right, typically the left, which would correspond to the needed
quibit and its amplitude pairs. Using this same concept im gonna set which qubit i want to add a gate to
by using a stride which tells the program how to group the amplitudes. Example:
    Lets say i want to apply a gate to the 2nd quibit and i have 3 quibits:
        array = [[a0, a1], [a2, a3], [a4, a5], [a6, a7]]
        bits = [[000, 001], [010, 011], [100, 101], [110, 110]]

    Im gonna look at the 2nd bit and match each one that looks alike to make my pairs, this is what 
    stride preps

The stride creates what we call a block, this block is the two pairs that the gate is applied to perform
the proper function of the gate, we use 3 variables, how many blocks, the num of groups in each block,
and the number of amplitudes in each group. The -1 automatically detects how many groups are needed 
based on the size of state, while there is two amplitudes per quibit so we need 2 groups per block, 
the last one is based on which quibit we are transforming

then we seperate the blocks by its bit one and zero into A and B copying it to preserve the original state

from there each gates formula is applied differing between each one
