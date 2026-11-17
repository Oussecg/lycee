from PyQt5.uic import loadUi
from PyQt5.QtWidgets import *
from pickle import *
from math import sqrt

def AjouterNbre():
    N = F.Nn.text()
    if 10 > int(N):
        QMessageBox.critical(F, "Erreur !", "Veuillez sasir un nombre >= 10 !")
    else:
        Ft = open("Nombres.txt", "a")
        Ft.write(str(N) + "\n")
        Ft.close()
        QMessageBox.information(F, "Confirmaton !", "L'entier " + str(N) + " a été ajouté")
        
def CréerTache1():
    Fb = open("Résultat.dat", "wb")
    Ft = open("Nombres.txt", "r")

    ch = Ft.readline()
    i = 0
    while not ch == "":
        N = int(ch[ : len(ch) - 1])
        test = est_lisse(N)
        msg = ""
        if test:
            msg = "Nombre Lisse"
        else:
            msg = "Nombre non Lisse"
        
        # Remplissage de Table Widget
        F.tW.insertRow(i)
        F.tW.setItem(i, 0, QTableWidgetItem(str(N)))
        F.tW.setItem(i, 1, QTableWidgetItem(msg))
        
        # Remplissage de Tableau
        Enr = dict(
            N= N,
            msg= msg
        )
        dump(Enr, Fb)
        
        ch = Ft.readline()
        i += 1
    Fb.close()
    Ft.close()
    
def est_lisse(x):
    for i in range(1, x + 1):
        if x % i == 0 and est_premier(i):
            dd = i
    test = True 
    if sqrt(x) < dd:
        test = False
    return test


def est_premier(x):
    nb = 0
    for i in range(2, x // 2 + 1):
        if x % i == 0:
            nb = nb + 1
    return nb == 0

def CréerTache2():
    Fb = open("Résultat.dat", "wb")
    Ft = open("Nombres.txt", "r")

    ch = Ft.readline()
    i = 0
    while not ch == "":
        X = int(ch[ : len(ch) - 1])
        Y = powerTrain(X)
        
        # Remplissage de Table Widget
        F.tW.insertRow(i)
        F.tW.setItem(i, 0, QTableWidgetItem(str(X)))
        F.tW.setItem(i, 1, QTableWidgetItem(str(Y)))
        
        # Remplissage de Tableau
        Enr = dict(
            X= X,
            Y= Y
        )
        dump(Enr, Fb)
        
        ch = Ft.readline()
        i += 1
    Fb.close()
    Ft.close()
    
def powerTrain(X):
    ch = str(X)
    Y = 1
    for i in range(len(ch)):
        if (i + 1) % 2 == 1:
            if int(ch[i]) == 0:
                Y = Y * 1
            elif i < len(ch) - 1:
                p = int(ch[i + 1])
                Y = Y * puiss(int(ch[i]), p)
            else:
                Y = Y * int(ch[i])
            
        
            
    return Y
            
def puiss(a, b):
    r = 1
    for i in range(b):
        r = r * a
    return r

def ListeNbre():
    F.lW.clear()
    Ft = open("Nombres.txt", "r")

    ch = Ft.readline()
    while not ch == "":
        F.lW.addItem(ch[ : len(ch) - 1])
        ch = Ft.readline() 
    Ft.close()

def AfficherResultat():
    rL = F.rL.isChecked()
    rP = F.rP.isChecked()
    if not (rL or rP):
        QMessageBox.critical(F, "Erreur !", "Veuillez choisir une tâche !")
    else:
        # Clear table
        F.tW.setRowCount(0)
        
        if rL:
            CréerTache1()
        else:
            CréerTache2()

def Supprimer():
    F.Nn.clear()
    F.lW.clear()
    F.tW.setRowCount(0)

app = QApplication([])
F = loadUi ("TraitementsNbr.ui")
F.show()
F.ajou.clicked.connect ( AjouterNbre )
F.affL.clicked.connect ( ListeNbre )
F.affR.clicked.connect ( AfficherResultat )
F.eff.clicked.connect ( Supprimer )
app.exec_()