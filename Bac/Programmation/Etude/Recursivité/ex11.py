def est_palandrome(ch):
    if ch == "":
        return True
    else:
        if ch[0] == ch[len(ch) - 1]:
            ch = ch[1 : ]
            ch = ch[ : len(ch)-1]
            return est_palandrome(ch)
        else:
            return False
        
# ----------------------------------------------------------------------------------------------------------------
ch = input("Ch= ")

if est_palandrome(ch):
    print(ch + " est palandrome")
else:
    print(ch + " n'est pas palandrome")