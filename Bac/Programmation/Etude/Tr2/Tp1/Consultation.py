from PyQt5.QtWidgets import *
from PyQt5.uic import *
from pickle import dump, load
from numpy import array

def Afficher():
    Fb = open("Reponses.dat", "rb")
    Enr = dict(
        NCIN= str,
        NomPrenom= str,
        Score=int
    )
    T = array([Enr] * 1000)
    
    # remplissage de tableau
    test = True 
    k = 0
    while test:
        try:
            En = load(Fb)
            T[k] = En
            k += 1
        except:
            test = False
    Fb.close()
            
    # trier de tableau
    test = True
    while test:
        test = False
        for i in range(k-1):
            if T[i]["Score"] > T[i+1]["Score"]:
                aux = T[i]
                T[i] = T[i+1]
                T[i+1] = aux
                test = True
    
    # affichage de donnés
    l = 0
    for i in range(k):
        if (T[i]["Score"] >= 3):
            w.tW.insertRow(l)
            w.tW.setItem(l, 0, QTableWidgetItem(T[i]["NCIN"]))
            w.tW.setItem(l, 1, QTableWidgetItem(T[i]["NomPrenom"]))
            w.tW.setItem(l, 2, QTableWidgetItem(str(T[i]["Score"])))
            l += 1
        


#---------Programme principal--------  
app=QApplication([])
w=loadUi("Interface_Consultation.ui")
w.show()
w.btAfficher.clicked.connect(Afficher)
app.exec()
