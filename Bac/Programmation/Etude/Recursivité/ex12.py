from numpy import array
from random import randint

def chercher(T, N, X, i):
    if i == N:
        return False
    elif T[i] == X:
        return True
    else:
        return chercher(T, N, X, i+1)

def remplir(N):
    for i in range(N):
        T[i] = randint(0, 9)
    print("T=", T)
    return T

def saisir():
    x = int(input("X= "))
    while not 0 <= x <= 9:
        x = int(input("X= "))
    return x
    
# ---------------------------------------------------------------------------------------------------------------
N = randint(3, 10)
T = array([int()]*N)
T = remplir(N)
X = saisir()
if chercher(T, N, X, 0):
    print(str(X) + " existe dans le tableau T")
else:
    print(str(X) + " n'existe pas dans le tableau T")
