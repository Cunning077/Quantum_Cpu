import math
import secrets

def choose_a(N):
    a = secrets.randbelow(N - 2) + 2
    gcd = math.gcd(a, N)
    if gcd > 1:
        return a, gcd
    return a, None

def check_factorable(N):
    if N < 4:
        return None
    if N % 2 == 0:
        return 2, N // 2
    return None

def find_gcd(a, N):
    gcd = math.gcd(a, N)

    if 1 < gcd < N:
        return gcd, N // gcd

    return None

def check_gcd(a, N):
    if math.gcd(a, N) == 1:
        return True
    return False
