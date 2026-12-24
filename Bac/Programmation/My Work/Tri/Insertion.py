from numpy import array
from random import randint

def saisir():
    N = int(input("N= "))
    while not 2 <= N <= 10:
        N = int(input("N= "))
    return N

def remplir(T, N):
    for i in range(N):
        T[i] = randint(0, 99)
        
def afficher(msg):
    print(msg)
    ch = ""
    for i in range(N):
        ch = ch + str(T[i]) + ", "
    print(ch[ : len(ch) - 2])
        
def trier(T, N):
    for i in range(1, N):
        p = i
        aux = T[i]
        while p > 0 and aux < T[p-1]:
            T[p] = T[p-1]
            p -= 1
        T[p] = aux


N = saisir()
T = array([int()] * N)
remplir(T, N)  
afficher("Avant Trier")
trier(T, N)
afficher("Aprés Trier")