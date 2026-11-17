from numpy import array
from random import randint

N = randint(4, 20)
T = array([int()]*N)

for i in range(N):
    T[i] = randint(0, 20)
print("Avant:", T)

for i in range(1, len(T)):
    aux = T[i]
    p = i
    while p > 0 and T[p - 1] > aux:
        T[p] = T[p - 1]
        p = p - 1
    T[p] = aux
print("Aprés:",  T)