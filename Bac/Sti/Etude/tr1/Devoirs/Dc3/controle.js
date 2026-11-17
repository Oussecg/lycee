function verif1(){
    let Np = document.getElementById("Np").value;
    if (! (Np.length == 8 && Np[2] == "/" && isNaN(Np.substring(0, 2)) == false && isNaN(Np.substring(3, 8)) == false)){
        alert("Error: N°Permis");
        return false;
    }

    let Nm = document.getElementById("nom").value;
    if (! (3 <= Nm.length && Nm.length <= 20 && est_alpha(Nm))){
        alert("Error: Nom");
        return false;
    }

    let Pr = document.getElementById("pr").value;
    if (! (3 <= pr.length && pr.length <= 20 && est_alpha(pr))){
        alert("Error: Prénom");
        return false;
    }

    let Gn = document.getElementsByName("Gen");
    if (! (Gn[0].checked && Gn[1].checked)){
        alert("Error: Genre");
        return false;
    }

    let vill = document.getElementsByName("vill").checkedIndex;
    if (0 >= vill){
        alert("Error: ville");
        return false;
    }
}

function est_alpha(ch){
    let test = true;
    let i = 0;
    while (test && i < ch.length){
        let c = ch[i].toUpperCase();
        if ("A" <=  c && c <= "Z"){
            i ++;
        } else{
            test = false;
        }
    }
    return false;
}

function verif2(){
    let Np = document.getElementById("Np").value;
    if (! (Np.length == 8 && Np[2] == "/" && isNaN(Np.substring(0, 2)) == false && isNaN(Np.substring(3, 8)) == false)){
        alert("Error: N°Permis");
        return false;
    }

    let mod = document.getElementsByName("mod").checkedIndex;
    if (0 >= mod){
        alert("Error: Modèle");
        return false;
    }

    let Sc = parseInt(document.getElementById("sec").value);
    if (! (1 <= Sc && Sc <= 5)){
        alert("Error: Sécurité");
        return false;
    }

    let Cond = parseInt(document.getElementById("cond").value);
    if (! (1 <= Cond && Cond <= 5)){
        alert("Error: Conduite");
        return false;
    }

    let Conf = parseInt(document.getElementById("conf").value);
    if (! (1 <= Conf && Conf <= 5)){
        alert("Error: Confort");
        return false;
    }

    let robot = document.getElementById("robo").value;
    let captcha = document.getElementById("cap").value;
    if (! (robot == captcha)){
        alert("Error: robot");
        return false;
    }
}

function est_alpha(ch){
    let test = true;
    let i = 0;
    while (test && i < ch.length){
        let c = ch[i].toUpperCase();
        if ("A" <=  c && c <= "Z"){
            i ++;
        } else{
            test = false;
        }
    }
    return false;
}

function DateAuj(){
    let d = new Date();
    let j = d.getDate();
    let m = d.getMonth() + 1;
    if (m.length == 1){
        m = "0"  + m
    }
    let y = d.getFullYear();
    let dn = y + "-" + m  + "-" + j
    document.getElementById("dt").value = dn;

    let res = "";
    for (let i = 0; i < array.length; i++) {
        res += String.fromCharCode(randint(65, 90));   
    }
    for (let i = 0; i < 3; i++) {
        res += String(randint(0, 9))
    }
    document.getElementById("cap").value = res;
}

function noteMoy(id){
    let cnt = document.getElementById(id).value;
    if (cnt == ""){
        alert("Doit être non vide !!!");
    } else{
        let out = document.getElementById("out").value;
        if (out == ":"){
            res = 0;
        } else{
            res = parseInt(out) * 3;
        }
        res += parseInt(cnt) ; 
        document.getElementById("out").innerHTML = String(Math.trunc(res/3));
    }
}

function randint(a, b){
    return Math.trunc(Math.random() * (b - a) + a);
}
