from PyQt5.QtWidgets import *
from PyQt5.uic import *
from pickle import dump, load
from numpy import array

def verif():
    Nc = w.nc.text()
    Np = w.np.text()
    test = False  
    if not( len(Nc) == 8 and Nc.isdecimal() and Nc[0] in {"0", "1"} ):
        QMessageBox.critical(w, "erreur", "N°CIN invalide")
    elif not( Np != "" and est_alpha(Np) ):
        QMessageBox.critical(w, "erreur", "Vérifier votre nom et votre prénom")
    else:
        test = True
    return test

def est_alpha(ch):
    test = True
    i = 0
    while test and i < len(ch):
        if "A" <= ch[i].upper() <= "Z" or ch[i] == " ":
            i += 1
        else:
            test = False
    return test

def Ajouter():
    if verif():
        Nc = w.nc.text()
        Np = w.np.text()
        S = calculerSc()
        Enr = dict(
            NCIN= Nc,
            NomPrenom= Np,
            Score=S
        )
        Fb = open("Reponses.dat", "ab")
        dump(Enr, Fb)
        Fb.close()
        
def calculerSc():
    S = 0
    cb2 = w.cb2.isChecked()
    cb3 = w.cb3.isChecked()
    if cb2 and cb3:
        S += 1
    rb1 = w.rb1.isChecked()
    if rb1:
        S += 2
    co = w.combo1.currentText()
    if co == "40":
        S += 3
    w.labScore.setText(str(S))
    return S

#---------Programme principal--------  
app=QApplication([])
w=loadUi("Interface_Candidat.ui")
w.show()
w.Valider.clicked.connect(Ajouter)
app.exec()
