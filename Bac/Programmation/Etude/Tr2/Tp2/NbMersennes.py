from PyQt5.QtWidgets import*
from PyQt5.uic import *
from PyQt5 import QtWidgets
from pickle import dump, load
#-------------------------------------------------------------------------------------
def Poids(ch):
    p = 0
    for i in range(len(ch)):
        if "A"<= ch[i] <= "Z":
            p += ord(ch[i]) - 64
    return p

def Afficher_noms():
    Ft = open("noms.txt", "r")
    ch = Ft.readline()
    ch = ch[ : len(ch) - 1]
    while ch != "":
        fen.lW.addItem(ch)
        ch = Ft.readline()
        ch = ch[ : len(ch) - 1]
    Ft.close()
    
def est_premier(x):
    nb = 0
    for i in range(2, x//2+1):
        if x % i == 0:
            nb += 1
    return nb == 0

def puiss(a, b):
    p = 1
    for i in range(b):
        p = p * a
    return p

def est_Mers(x):
    M = 0
    N = 1
    while M < x:
        if est_premier(N):
            M = puiss(2, N) - 1
        N += 1
    return M == x
    

def enregistrer():
    Ft = open("noms.txt", "r")
    Fb = open("Mersenne.dat", "wb")
    ch = Ft.readline()
    ch = ch[ : len(ch) - 1]
    k = 0
    while ch != "":
        S = Poids(ch)
        if est_Mers(S):
            # Remplissage de la fichier
            Enr = dict(
                Nom= ch,
                Poi= S
            )
            dump(Enr, Fb)
            
            # Affichage dans la table widget
            fen.tW.insertRow(k)
            fen.tW.setItem(k, 0, QTableWidgetItem(str(ch)))
            fen.tW.setItem(k, 1, QTableWidgetItem(str(S)))
            k += 1
            
        ch = Ft.readline()
        ch = ch[ : len(ch) - 1]
    if k == 0:
        fen.res.setText("Aucun gagnat")
    else:
        QMessageBox.information(fen, "Information", str(k) + " Gagnants")
    Fb.close()   
    Ft.close()
    
def Fermer():
    fen.close()

#-------------------------------------------------------------------------------------
app = QApplication([])
fen = loadUi("InterfaceMersenne.ui")
fen.show()
fen.aN.clicked.connect(Afficher_noms)
fen.eA.clicked.connect(enregistrer)
fen.Fer.clicked.connect(Fermer)
app.exec()