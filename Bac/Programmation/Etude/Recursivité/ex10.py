def existe(ch, c):
    if ch == "":
        return False
    else:
        if ch[0].upper() == c.upper():
            return True
        else:
            return existe(ch[1 : ], c)

# ----------------------------------------------------------------------------------------------------------------
ch = input("Ch= ")
c = input("C= ")

if existe(ch, c):
    print("'" + c + "' existe dans '" + ch + "'")
else:
    print("'" + c + "' n'existe pas dans '" + ch + "'")