import numpy as np, pygame as pg, random, json, os, math, sys
from heroi import humano
pg.init()
W, A = 960, 600
tela = pg.display.set_mode((W, A), pg.SCALED); pg.display.set_caption("Cinzas do Sinal")
F = pg.font.Font(None, 26)
MW, MH = 3200, 2400
# nome, raridade, ataque, vida, cor
H = [("Nara",3,18,120,(196,110,70)),("Téo",3,22,100,(230,200,70)),("Bia",3,16,140,(170,150,120)),
     ("Ícaro",4,30,170,(90,190,180)),("Dra. Salma",4,24,210,(230,240,230)),
     ("Vésper",5,46,260,(170,130,240)),("Corvo de Cobre",5,54,220,(225,95,90))]
CIDADES = [pg.Rect(200,200,600,450), pg.Rect(2300,1650,650,500)]
FLORESTAS = [pg.Rect(1100,150,900,700), pg.Rect(150,1300,1000,850)]
LAGO = pg.Rect(1400,1150,500,380)
rnd = random.Random(7)
casas = [pg.Rect(c.x+40+i*190, c.y+40+j*220, 110, 90) for c in CIDADES for i in range(3) for j in range(2)]
arvores = [(rnd.randrange(f.left,f.right), rnd.randrange(f.top,f.bottom)) for f in FLORESTAS for _ in range(70)]
solidos = casas + [pg.Rect(x-10,y-5,20,30) for x,y in arvores]
BAUS = [(1500,300),(1850,750),(300,1900),(1000,1500),(2900,300),(2600,900),(700,500),(2850,2050),(1650,1750),(3050,1200)]
MAR = (38,120,165)
mapa = pg.Surface((MW,MH)); mapa.fill(MAR)
ILHAS = [((600,500),550,400,(150,185,95)), ((1600,500),620,430,(55,130,110)), ((700,1750),620,520,(175,100,150)),
         ((2600,1850),540,430,(205,185,120)), ((2800,650),360,520,(185,200,215))]
for a,b in ((0,1),(1,4),(0,2),(2,3),(3,4)):
    pg.draw.line(mapa,(150,125,95),ILHAS[a][0],ILHAS[b][0],100)
for (cx,cy),rx,ry,cor in ILHAS:
    for n in range(14):
        a = n*math.tau/14
        pg.draw.circle(mapa,cor,(cx+int(math.cos(a)*rx*.65),cy+int(math.sin(a)*ry*.65)),int(min(rx,ry)*(.3+rnd.random()*.15)))
    pg.draw.ellipse(mapa,cor,(cx-rx*.75,cy-ry*.75,rx*1.5,ry*1.5))
NEVE, DESERTO, SOMBRA, PANTANO = (226,232,240), (206,170,104), (98,70,120), (72,112,90)
def mancha(cx,cy,r,cor):
    pg.draw.circle(mapa,cor,(cx,cy),r)
    for n in range(16):
        a = n*math.tau/16
        pg.draw.circle(mapa,cor,(int(cx+math.cos(a)*r),int(cy+math.sin(a)*r)),int(r*(.15+rnd.random()*.3)))
for cx,cy,r in ((1150,900,380),(1700,1150,480),(2300,1100,380),(1500,1800,420),(2050,1650,300)):
    mancha(cx,cy,r,(96,145,78))
mancha(520,800,330,DESERTO); mancha(330,520,200,DESERTO)
mancha(1650,2030,380,NEVE); mancha(1350,2100,260,NEVE)
mancha(1750,1150,290,SOMBRA); mancha(2850,500,300,PANTANO)
for rio in (((950,0),(1100,600),(1000,1100),(1250,1500),(1150,2400)), ((3200,1350),(2500,1300),(2150,1550),(2000,2400))):
    pg.draw.lines(mapa,MAR,False,rio,55)
for q in BAUS: pg.draw.circle(mapa,(120,160,100),q,110)
for c in CIDADES: pg.draw.rect(mapa,(175,165,150),c,border_radius=40)
for a,b in ((0,1),(1,4),(0,2),(2,3),(3,4)): pg.draw.line(mapa,(158,128,88),ILHAS[a][0],ILHAS[b][0],38)
for a,b in (((500,425),(700,500)),((1500,300),(1850,750)),((2625,1900),(2850,2050)),((700,1750),(300,1900))):
    pg.draw.line(mapa,(158,128,88),a,b,30)
for n in range(5000):
    x,y = rnd.randrange(MW), rnd.randrange(MH)
    cor = mapa.get_at((x,y))[:3]
    if cor != MAR: pg.draw.circle(mapa,[max(0,v-22) for v in cor],(x,y),rnd.randrange(4,12))
chao = pg.surfarray.array3d(mapa)
solo = np.any(chao != MAR, axis=2)
zonas = chao.copy()
def terra(x,y): return 0<=x<MW and 0<=y<MH and bool(solo[int(x),int(y)])
def suave(a, w, h):
    g = pg.surfarray.make_surface(np.repeat(a[:,:,None],3,2).astype(np.uint8))
    g = pg.transform.smoothscale(pg.transform.smoothscale(g,(w,h)),(MW,MH))
    return pg.surfarray.array3d(g)[:,:,0].astype(np.float32)/255
gerador = np.random.default_rng(7)
def ruido(w,h): return suave(gerador.integers(0,256,(w,h)),w,h)
relevo = ruido(24,18)*.5 + ruido(80,60)*.3 + ruido(320,240)*.2
costa = suave(solo*255,64,48)
luz = np.clip(1 + (relevo-np.roll(relevo,(14,14),(0,1)))*1.6 + (ruido(800,600)-.5)*.35, .6, 1.35)
cor = chao.astype(np.float32)
cor[solo & (relevo>.58)] = cor[solo & (relevo>.58)]*.5 + np.float32((125,120,112))*.5
cor[solo & (costa<.72)] = (214,194,148)
cor[~solo] = np.float32((22,72,112)) + costa[~solo,None]*np.float32((60,190,150))
cor[solo] *= luz[solo,None]
cor[~solo] *= (.9 + ruido(400,300)[~solo,None]*.2)
chao = np.clip(cor,0,255).astype(np.uint8)
mapa = pg.surfarray.make_surface(chao)
del relevo, costa, luz, cor
arvores = [a for a in arvores if terra(*a)]
def zona(x,y): return tuple(int(v) for v in zonas[x,y])
montes = []
for n in range(2500):
    x,y = rnd.randrange(1000,2100), rnd.randrange(1700,2350)
    if len(montes) < 22 and all(zona(min(MW-1,x+a),min(MH-1,y+b)) == NEVE for a,b in ((0,0),(70,0),(-70,0),(0,70),(0,-70))) and all(math.dist((x,y),q)>160 for q in BAUS+montes):
        montes.append((x,y))
solidos += [pg.Rect(x-45,y-30,90,60) for x,y in montes]
enfeites = []
while len(enfeites) < 1400:
    x,y = rnd.randrange(MW), rnd.randrange(MH)
    if terra(x,y):
        tipos = {NEVE:["pedra"], DESERTO:["cacto","pedra"], SOMBRA:["cristal","pedra"], PANTANO:["capim","arbusto"]}
        enfeites.append((x,y,rnd.choice(tipos.get(zona(x,y), ["capim"]*5+["flor"]*2+["pedra","arbusto"]))))
ARQ = os.path.join(os.path.expanduser("~"), "cinzas_mundo.json")
S = {"cr":1600,"own":{"0":1},"ativo":0,"pity":0,"xp":0,"baus":[],"abates":0,"chefe":0,"pago":0,"pos":[500,430]}
if os.path.exists(ARQ):
    try: S.update(json.load(open(ARQ)))
    except (OSError, ValueError): pass
def salvar():
    S["pos"] = [p.x, p.y]
    with open(ARQ,"w") as f: json.dump(S,f)
def nivel(): return 1 + S["xp"]//200
def forca(i): return (1+.1*(nivel()-1))*(1+.15*(S["own"][str(i)]-1))
def vmax(): return int(H[S["ativo"]][3]*forca(S["ativo"]))
p = pg.Vector2(S["pos"] if terra(*S["pos"]) else (500,430)); ang = passos = 0; hp = vmax(); direc = pg.Vector2(1,0)
def inimigo(x,y,chefe=False):
    v = 900 if chefe else 80
    return {"p":pg.Vector2(x,y),"casa":pg.Vector2(x,y),"hp":v,"max":v,"chefe":chefe,"cd":0,"volta":0}
inimigos = [inimigo(x,y) for x,y in [(1200,400),(1600,600),(1900,300),(500,1600),(900,1900),(400,2100),(2700,500),(3000,800),(2000,1900),(1300,1800),(2200,1100),(1100,1100)]]
inimigos.append(inimigo(2900,550,True))
msg, tmsg = "Mouse: olhar e atacar. E poder, Q ultimate, F interagir, F11 tela cheia.", 8000
ataque = esq = espera = energia = poder = 0
preso, capturado = True, None
hz = 200
if "--tela-cheia" in sys.argv: pg.display.toggle_fullscreen()
menu = False
def avisar(t):
    global msg, tmsg
    msg, tmsg = t, 3500
def invocar(n):
    if S["cr"] < 160*n: avisar("Créditos insuficientes."); return
    S["cr"] -= 160*n; saiu = []
    for _ in range(n):
        S["pity"] += 1; x = random.random()
        r = 5 if S["pity"]>=50 or x<.02 else 4 if x<.14 else 3
        if r == 5: S["pity"] = 0
        i = random.choice([k for k,h in enumerate(H) if h[1]==r])
        S["own"][str(i)] = S["own"].get(str(i),0)+1; saiu.append(f"{H[i][0]} {r}★")
    avisar(", ".join(saiu)); salvar()
def bater(mult, alcance):
    global energia
    for e in inimigos:
        d = e["p"]-p
        if e["hp"]>0 and d.length()<alcance and (mult>1 or d.dot(direc)>0):
            e["hp"] -= H[S["ativo"]][2]*forca(S["ativo"])*mult
            if mult == 1: energia = min(100, energia+12)
            if e["hp"] <= 0:
                e["volta"] = 30000; S["xp"] += 500 if e["chefe"] else 50
                S["cr"] += 1600 if e["chefe"] else 40; S["abates"] += 1
                if e["chefe"]: S["chefe"] = 1; avisar("O Colosso caiu! +1600 créditos")
def texto(t,x,y,cor=(255,250,235)):
    tela.blit(F.render(t,True,(0,0,0)),(x+1,y+1)); tela.blit(F.render(t,True,cor),(x,y))
def heroi(x,y,i):
    pg.draw.ellipse(tela,(30,40,30),(x-14,y+14,28,10))
    pg.draw.rect(tela,H[i][4],(x-11,y-6,22,24),border_radius=5)
    pg.draw.circle(tela,(225,180,145),(x,y-14),10)
    pg.draw.rect(tela,H[i][4],(x-11,y-26,22,8),border_radius=3)
def barra(x,y,w,f,cor):
    pg.draw.rect(tela,(20,20,30),(x,y,w,8)); pg.draw.rect(tela,cor,(x,y,int(w*max(0,min(1,f))),8))

relogio = pg.time.Clock()
while True:
    dt = relogio.tick(60); agora = pg.time.get_ticks()
    for ev in pg.event.get():
        if ev.type == pg.QUIT: salvar(); pg.quit(); sys.exit()
        if ev.type == pg.WINDOWFOCUSLOST: preso = False
        if ev.type == pg.MOUSEMOTION and preso and not menu: ang += ev.rel[0]*.0035; hz = max(20,min(400,hz-ev.rel[1]*.8))
        if ev.type == pg.MOUSEBUTTONDOWN and ev.button == 1 and not menu:
            if not preso: preso = True
            elif espera <= 0: ataque, espera = 320, 380; bater(1,90)
        if ev.type == pg.MOUSEBUTTONDOWN and ev.button == 3 and preso and not menu and esq <= -600: esq = 300
        if ev.type != pg.KEYDOWN: continue
        k = ev.key
        if k == pg.K_F11: pg.display.toggle_fullscreen()
        elif k in (pg.K_LALT,pg.K_RALT): preso = not preso
        elif k == pg.K_TAB:
            if not ev.mod & pg.KMOD_ALT: menu = not menu; preso = True
        elif menu:
            if k == pg.K_1: invocar(1)
            if k == pg.K_2: invocar(10)
            if k == pg.K_r:
                tem = sorted(map(int,S["own"])); S["ativo"] = tem[(tem.index(S["ativo"])+1)%len(tem)]
                hp = min(hp, vmax())
        elif k in (pg.K_LSHIFT,pg.K_RSHIFT) and esq <= -600: esq = 300
        elif not preso: pass
        elif k == pg.K_e and poder <= 0: poder, ataque = 5000, 300; bater(2.5,150); energia = min(100,energia+20)
        elif k == pg.K_q and energia >= 100: energia = 0; ataque = 500; bater(6,280)
        elif k == pg.K_f:
            for n,(x,y) in enumerate(BAUS):
                if n not in S["baus"] and p.distance_to((x,y))<60:
                    S["baus"].append(n); S["cr"] += 320; S["xp"] += 60; avisar("Baú aberto! +320 créditos"); salvar()
            if any(p.distance_to(c.center)<90 for c in CIDADES): hp = vmax(); avisar("Você descansou na praça."); salvar()
    if capturado != (preso and not menu):
        capturado = preso and not menu
        pg.event.set_grab(capturado); pg.mouse.set_visible(not capturado)
    andando = False
    if capturado:
        t = pg.key.get_pressed()
        direc = pg.Vector2(math.cos(ang), math.sin(ang))
        anda = t[pg.K_w]-t[pg.K_s]
        mov = direc*anda + pg.Vector2(-direc.y,direc.x)*(t[pg.K_d]-t[pg.K_a])
        if esq > 0 and not mov.length(): mov = -direc
        if mov.length(): mov.normalize_ip(); passos += dt; andando = True
        passo = mov*(.6 if esq>0 else .24)*dt
        poder -= dt
        for eixo in (pg.Vector2(passo.x,0), pg.Vector2(0,passo.y)):
            n = p+eixo
            if terra(n.x,n.y) and pg.Rect(n.x-10,n.y-9,20,18).collidelist(solidos)<0: p = n
        espera -= dt; ataque -= dt; esq -= dt; tmsg -= dt
        for e in inimigos:
            if e["hp"] <= 0:
                e["volta"] -= dt
                if e["volta"] <= 0 and not e["chefe"]: e["hp"], e["p"] = e["max"], pg.Vector2(e["casa"])
                continue
            d = p-e["p"]
            alvo = d if d.length()<280 else e["casa"]-e["p"]
            if alvo.length()>35: e["p"] += alvo.normalize()*(.09 if e["chefe"] else .13)*dt
            e["cd"] -= dt
            if d.length() > (80 if e["chefe"] else 45): e["cd"] = max(e["cd"], 600)
            elif e["cd"] <= 0:
                e["cd"] = 1300
                if esq > 0: energia = min(100,energia+35); avisar("Esquiva perfeita!")
                else: hp -= 45 if e["chefe"] else 14
        if hp <= 0:
            p = pg.Vector2(500,430); hp = vmax(); avisar("Você caiu e voltou para a cidade.")
        if not S["pago"] and len(S["baus"])>=3 and S["abates"]>=5:
            S["pago"] = 1; S["cr"] += 800; avisar("Missão concluída! +800 créditos")

    lado = pg.Vector2(-direc.y, direc.x); C = p-direc*160
    H_ = int(hz); alt = (470+(H_-200)*.4-H_)/3
    linhas = (A-H_+2)//3
    d = 480*alt/(np.arange(linhas)*3+1.5)
    q = (np.arange(320)*3+1.5-480)/480
    X = C.x + d[None,:]*(direc.x + q[:,None]*lado.x)
    Y = C.y + d[None,:]*(direc.y + q[:,None]*lado.y)
    piso = chao[np.clip(X,0,MW-1).astype(int), np.clip(Y,0,MH-1).astype(int)]
    nevoa = np.clip((d-350)/1100,0,.85)[None,:,None]
    piso = (piso*(1-nevoa) + np.float32((165,205,235))*nevoa).astype(np.uint8)
    for y in range(0,H_+1,4):
        v = max(0,200-(H_-y))
        pg.draw.rect(tela,(90+v*3//4,160+v*2//5,235),(0,y,W,4))
    sol = (480-ang*300) % 1900
    pg.draw.circle(tela,(255,240,190),(sol,H_-150),34)
    for n in range(9):
        cx, cy = (n*260-ang*300) % 2340 - 200, H_-90-(n*47)%110
        for dx,dy,r in ((0,0,24),(28,-10,30),(60,2,22)): pg.draw.circle(tela,(240,245,250),(cx+dx,cy+dy),r)
    for base,pico,tom in ((0,75,(125,160,195)),(2,45,(90,130,160))):
        pts = [(x, H_-pico*abs(math.sin((x/170+ang*2.8+base)))*(.6+.4*math.sin(x/61+ang*8+base))) for x in range(0,W+20,20)]
        pg.draw.polygon(tela,tom,[(0,H_)]+pts+[(W,H_)])
    tela.blit(pg.transform.scale(pg.surfarray.make_surface(piso),(960,linhas*3)),(0,H_))
    coisas = []
    def ver(x,y,tipo,dado=None):
        rel = pg.Vector2(x,y)-C; z = rel.dot(direc)
        if 40 < z < 1300:
            k = 480/z; sx = 480+rel.dot(lado)*k
            if -300 < sx < W+300: coisas.append((z,sx,H_+alt*k,k,tipo,dado))
    for x,y,tipo in enfeites:
        if abs(x-p.x)<750 and abs(y-p.y)<750: ver(x,y,tipo)
    for x,y in arvores: ver(x,y,"arvore")
    for c in casas:
        if -100 < (pg.Vector2(c.center)-C).dot(direc) < 1300:
            perto = pg.Vector2(max(c.left,min(C.x,c.right)), max(c.top,min(C.y,c.bottom)))
            coisas.append(((perto-C).dot(direc),0,0,1,"casa",c))
    for q_ in montes: ver(*q_,"monte")
    for n,q_ in enumerate(BAUS): ver(*q_,"bau",n)
    for e in inimigos:
        if e["hp"]>0: ver(*e["p"],"inimigo",e)
    ver(*p,"heroi")
    def face(cor, pts):
        v = []
        for a,b,h in pts:
            r = pg.Vector2(a,b)-C
            v.append((r.dot(lado), alt-h, r.dot(direc)))
        corte = []
        for n,p1 in enumerate(v):
            p0 = v[n-1]
            if (p0[2]>=20) != (p1[2]>=20):
                f = (20-p0[2])/(p1[2]-p0[2])
                corte.append(tuple(p0[m]+(p1[m]-p0[m])*f for m in range(3)))
            if p1[2] >= 20: corte.append(p1)
        if len(corte) > 2:
            tl = [(480+480*a/z, H_+480*b/z) for a,b,z in corte]
            pg.draw.polygon(tela,cor,tl); pg.draw.polygon(tela,(70,50,45),tl,1)
    def casa3d(c):
        e,d_,n,su,m = c.left,c.right,c.top,c.bottom,c.centerx
        A_, T = 90, 150
        if C.y > su:
            face((225,210,180), [(e,su,0),(d_,su,0),(d_,su,A_),(m,su,T),(e,su,A_)])
            face((95,65,55), [(m-14,su,0),(m+14,su,0),(m+14,su,55),(m-14,su,55)])
            for q_ in (e+14, d_-36): face((120,180,210), [(q_,su,35),(q_+22,su,35),(q_+22,su,62),(q_,su,62)])
        if C.y < n: face((200,186,158), [(e,n,0),(d_,n,0),(d_,n,A_),(m,n,T),(e,n,A_)])
        for px,fora,tom,telha in ((e,C.x<e,(188,172,145),(150,68,58)), (d_,C.x>d_,(240,226,196),(180,88,70))):
            if fora:
                face(tom, [(px,n,0),(px,su,0),(px,su,A_),(px,n,A_)])
                face((120,180,210), [(px,n+30,35),(px,n+55,35),(px,n+55,62),(px,n+30,62)])
            # água do telhado, visível se a câmera estiver do lado de fora do plano
            sinal = -1 if px == e else 1
            if (C.x-m)*sinal*(T-A_) + (alt-T)*(c.width/2) > 0:
                face(telha, [(px+sinal*6,n,A_-4),(px+sinal*6,su,A_-4),(m,su,T),(m,n,T)])
    for z,x,y,k,tipo,dado in sorted(coisas, key=lambda c:-c[0]):
        def R(a,b,w,h,cor): pg.draw.rect(tela,cor,(x+a*k,y+b*k,w*k+1,h*k+1),border_radius=int(3*k))
        def O(a,b,r,cor): pg.draw.circle(tela,cor,(x+a*k,y+b*k),r*k)
        if tipo == "monte":
            forma = lambda c,*v: pg.draw.polygon(tela,c,[(x+a*k,y+b*k) for a,b in v])
            forma((110,118,140),(-110,0),(0,-210),(110,0)); forma((78,86,110),(0,-210),(110,0),(20,0))
            forma((245,248,252),(-38,-137),(0,-210),(38,-137),(14,-150),(0,-132),(-16,-152))
        elif tipo == "cacto": R(-5,-45,10,45,(60,125,75)); R(-18,-32,13,7,(60,125,75)); R(-18,-44,7,14,(60,125,75)); R(5,-24,13,7,(60,125,75)); R(11,-36,7,14,(60,125,75))
        elif tipo == "cristal":
            pg.draw.polygon(tela,(180,110,240),[(x-9*k,y),(x,y-38*k),(x+9*k,y)])
            pg.draw.polygon(tela,(225,185,255),[(x,y),(x,y-38*k),(x+9*k,y)])
        elif tipo == "capim":
            for a in (-7,0,7): pg.draw.line(tela,(75,135,60),(x,y),(x+a*k,y-14*k),max(1,int(2*k)))
        elif tipo == "flor": R(-1,-10,2,10,(70,120,60)); O(0,-12,4,(245,215,90) if int(dado or 0)==0 else (220,120,200))
        elif tipo == "pedra": R(-14,-12,28,14,(115,115,120)); R(-9,-17,17,9,(150,150,152))
        elif tipo == "arbusto": O(-9,-8,11,(40,100,55)); O(9,-8,11,(45,110,58)); O(0,-15,12,(65,135,70))
        elif tipo == "arvore":
            O(0,0,16,(45,70,50)); R(-6,-40,12,40,(95,65,50))
            for j,(tom) in enumerate(((28,82,58),(38,102,68),(52,122,78))):
                pg.draw.polygon(tela,tom,[(x-(38-j*8)*k,y-(30+j*28)*k),(x,y-(85+j*28)*k),(x+(38-j*8)*k,y-(30+j*28)*k)])
        elif tipo == "casa": casa3d(dado)
        elif tipo == "bau": R(-16,-22,32,22,(90,80,65) if dado in S["baus"] else (235,175,50))
        elif tipo == "inimigo":
            r = 40 if dado["chefe"] else 16
            O(0,-r,r,(255,120,90) if dado["cd"]<350 else (85,90,115)); O(0,-r-4,r/3,(255,225,90))
            barra(x-r*k, y-(2*r+14)*k, 2*r*k, dado["hp"]/dado["max"], (228,96,94))
        else:
            u = k*.72
            golpe = 1-min(ataque,320)/320 if ataque > 0 else None
            img = humano(H[S["ativo"]][4], passos*.012, golpe, andando, u*2)
            img = pg.transform.smoothscale(img, (int(130*u), int(130*u)))
            if esq > 0:
                vulto = img.copy(); vulto.set_alpha(80)
                for desvio in (-45,45): tela.blit(vulto, (x-65*u+desvio, y-118*u))
            tela.blit(img, (x-65*u, y-118*u))
    if any(n not in S["baus"] and p.distance_to(q_)<60 for n,q_ in enumerate(BAUS)): texto("F: abrir baú",430,300)
    texto(f"{H[S['ativo']][0]}  nível {nivel()}  créditos {S['cr']}",15,12)
    barra(15,36,220,hp/vmax(),(88,196,120)); barra(15,50,220,energia/100,(242,177,52))
    texto("Missão: "+("concluída. Cace o Colosso no nordeste!" if S["pago"] else f"baús {min(3,len(S['baus']))}/3, abates {min(5,S['abates'])}/5"),15,66)
    tela.blit(pg.transform.scale(mapa,(160,120)),(790,10))
    for n,(x,y) in enumerate(BAUS):
        if n not in S["baus"]: pg.draw.circle(tela,(230,170,50),(790+x//20,10+y//20),3)
    if not S["chefe"]: pg.draw.circle(tela,(230,80,80),(935,37),5)
    pg.draw.circle(tela,(255,255,255),(790+int(p.x)//20,10+int(p.y)//20),4)
    texto("Tab: invocar e trocar",15,A-28)
    if tmsg > 0: texto(msg,15,A-56,(255,230,140))
    texto("Poder (E): " + (f"{math.ceil(poder/1000)}s" if poder>0 else "pronto"), 700, A-56)
    texto("Ultimate (Q): " + ("pronto" if energia>=100 else f"{int(energia)}%"), 700, A-28)
    if not preso and not menu: texto("Pausado. Clique para voltar ao jogo.", 320, 260)
    if menu:
        pg.draw.rect(tela,(29,36,51),(180,110,600,360),border_radius=16)
        texto(f"Invocação. 5★ garantido em {50-S['pity']}. Créditos {S['cr']}",210,135)
        texto("1: invocar 1 (160)    2: invocar 10 (1600)    R: trocar herói    Tab: voltar",210,165)
        for n,i in enumerate(sorted(map(int,S["own"]))):
            texto(f"{'> ' if i==S['ativo'] else ''}{H[i][0]}  {H[i][1]}★  cópias {S['own'][str(i)]}",230,210+n*30,H[i][4])
        if tmsg > 0: texto(msg[:70],210,435,(255,230,140))
    pg.display.flip()
