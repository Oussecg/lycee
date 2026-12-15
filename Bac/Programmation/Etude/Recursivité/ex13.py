from numpy import array
from random import randint

def calculer(T, N, i):
    if i == N:
        return 0
    else:
        return T[i] + calculer(T, N, i+1)

def remplir(N):
    for i in range(N):
        T[i] = randint(0, 9)
    print("T=", T)
    return T
    
# ---------------------------------------------------------------------------------------------------------------
N = randint(3, 10)
T = array([int()]*N)
T = remplir(N)
print("La somme d'entiers de tableau T est " + str(calculer(T, N, 0)))


