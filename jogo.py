import numpy as np, pygame as pg, random, json, os, math, sys
from heroi import humano
import base64, io, mapa_img
pg.init()
W, A = 960, 600
tela = pg.display.set_mode((W, A), pg.SCALED); pg.display.set_caption("Cinzas do Sinal")
F = pg.font.Font(None, 26)
MW, MH = 4096, 2304
# nome, raridade, ataque, vida, cor
H = [("Nara",3,18,120,(196,110,70)),("Téo",3,22,100,(230,200,70)),("Bia",3,16,140,(170,150,120)),
     ("Ícaro",4,30,170,(90,190,180)),("Dra. Salma",4,24,210,(230,240,230)),
     ("Vésper",5,46,260,(170,130,240)),("Corvo de Cobre",5,54,220,(225,95,90))]
# posições em pixels da imagem do mapa (1 pixel = 2 unidades do mundo)
def pts(*v): return [(x*2,y*2) for x,y in v]
CIDADES = [pg.Rect(2174,880,200,200), pg.Rect(3120,1500,200,200)]
BAUS = pts((608,250),(230,140),(520,690),(780,640),(1450,340),(1780,190),(1600,720),(1620,880),(230,920),(1400,690))
INICIO = (2274,1200)
dados = io.BytesIO(base64.b64decode(mapa_img.DADOS))
original = pg.image.load(dados, "mapa.jpg")
mapa = pg.transform.smoothscale(original, (MW,MH))
chao = pg.surfarray.array3d(mapa)
r_, g_, b_ = (chao[:,:,n].astype(np.int16) for n in range(3))
agua = (b_ > 90) & (r_ < 100) & (b_ > r_+45) & (g_ > r_+25)
# suaviza para que pixels soltos não virem paredes
m = pg.surfarray.make_surface(np.repeat((agua*255).astype(np.uint8)[:,:,None],3,2))
m = pg.transform.smoothscale(pg.transform.smoothscale(m,(256,144)),(MW,MH))
solo = pg.surfarray.array3d(m)[:,:,0] < 160
solo |= (r_ > 170) & (g_ > 130) & (b_ < 160)   # estradas e areia
del r_, g_, b_, agua, m
for x,y in BAUS + [INICIO]: solo[x-40:x+40, y-40:y+40] = True
solo[:40] = False; solo[-40:] = False; solo[:,:40] = False; solo[:,-40:] = False
def terra(x,y): return 0<=x<MW and 0<=y<MH and bool(solo[int(x),int(y)])
casas, arvores, montes, enfeites, solidos, props = [], [], [], [], [], []
rnd = random.Random(7)
pintura = chao            # cores da imagem, usadas para saber o que levantar
vilas = pts((230,75),(610,195),(1340,180),(230,520),(1445,430),(780,580),(1355,670),(1265,760),(1610,800),(1900,940),(1285,1000),(180,930),(590,690),(860,870),(1137,420))
livres = BAUS + [INICIO]
def vago(x,y,d): return all(math.dist((x,y),q) > d for q in livres)
def estrada(x,y):
    r,g,b = (int(v) for v in pintura[x,y]); return r>170 and g>130 and b<170
for cx,cy in vilas:
    for dx,dy in ((-110,-80),(110,-80),(-150,70),(150,70)):
        c = pg.Rect(cx+dx-55, cy+dy-45, 110, 90)
        if terra(*c.center) and vago(*c.center,110): casas.append(c); solidos.append(c)
def monte(x,y,cor,tam):
    props.append((x,y,"monte",(cor,tam)))
    if vago(x,y,150): solidos.append(pg.Rect(x-45,y-30,90,60))
for q in pts((580,100),(690,110),(760,55),(850,45),(840,155),(900,240),(930,290),(880,365),(370,235),(450,205),(510,130),(1160,60),(1220,110),(1150,180),(1100,240)):
    monte(*q,(108,112,128),1.0)
for q in pts((1605,610),(1675,680),(1790,650),(1850,740),(1790,820),(1780,910),(1600,965),(1660,990),(1560,1045),(1690,1020),(1860,1060)):
    monte(*q,(150,95,65),.75)
monte(3770,150,(75,55,55),1.7)
props += [(2044,180,"farol",(90,200,255)), (124,1190,"farol",(220,80,70)), (1044,800,"gigante",None)]
props += [(x,y,"farol",(175,60,55)) for x,y in pts((1105,385),(1170,385),(1137,365))]
for gx in range(60,MW-60,58):
    for gy in range(60,MH-60,58):
        x,y = gx+rnd.randrange(-18,19), gy+rnd.randrange(-18,19)
        r,g,b = (int(v) for v in pintura[x,y])
        if not terra(x,y) or estrada(x,y) or not vago(x,y,100) or any(math.dist((x,y),v)<230 for v in vilas): continue
        if x<1100 and y<600: tipo, cor = ("pinho",(205,225,235)) if b>110 else (None,None)
        elif r>200 and b>140 and g<185: tipo, cor = "copa", (240,150,195)
        elif x>2900 and y<1350 and r>120 and g<135 and b<80 and r>g+35: tipo, cor = "copa", (215,105,35)
        elif g>r+8 and g<165 and b<110: tipo, cor = rnd.choice((("pinho",(40,105,55)),("copa",(62,135,58))))
        else: tipo, cor = None, None
        if tipo:
            props.append((x,y,tipo,cor)); solidos.append(pg.Rect(x-8,y-5,16,14))
# chão limpo: cores suaves do mapa, mantendo estradas, lava e água
macio = pg.surfarray.array3d(pg.transform.smoothscale(pg.transform.smoothscale(mapa,(256,144)),(MW,MH)))
r_,g_,b_ = (pintura[:,:,n] for n in range(3))
manter = ((r_>170)&(g_>130)&(b_<170)) | ((r_>200)&(g_<130)&(b_<70)&(np.arange(MH)[None,:]<600))
chao = np.where(manter[:,:,None], pintura, macio)
chao[~solo] = (38,125,165)
for cx,cy in vilas:
    xs, ys = np.ogrid[-170:170,-170:170]
    area = chao[cx-170:cx+170, cy-170:cy+170]
    area[(xs*xs+ys*ys < 170*170)[:area.shape[0],:area.shape[1]]] = (178,164,136)
grao = np.repeat(np.repeat(np.random.default_rng(3).integers(-9,10,(MW//8,MH//8),np.int8),8,0),8,1)
chao = np.clip(chao.astype(np.int16)+grao[:,:,None],0,255).astype(np.uint8)
del pintura, macio, manter, r_, g_, b_, grao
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
if S.get("mapa") != 2: S.update(mapa=2, baus=[], pos=list(INICIO))
p = pg.Vector2(S["pos"] if terra(*S["pos"]) else INICIO); ang = passos = 0; hp = vmax(); direc = pg.Vector2(1,0)
def inimigo(x,y,chefe=False):
    v = 900 if chefe else 80
    return {"p":pg.Vector2(x,y),"casa":pg.Vector2(x,y),"hp":v,"max":v,"chefe":chefe,"cd":0,"volta":0}
inimigos = [inimigo(x,y) for x,y in pts((420,320),(700,250),(900,650),(300,650),(1300,700),(1550,330),(1760,250),(1500,780),(1700,700),(200,250),(330,850),(800,300))]
inimigos.append(inimigo(3580,460,True))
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
            p = pg.Vector2(INICIO); hp = vmax(); avisar("Você caiu e voltou para a cidade.")
        if not S["pago"] and len(S["baus"])>=3 and S["abates"]>=5:
            S["pago"] = 1; S["cr"] += 800; avisar("Missão concluída! +800 créditos")

    lado = pg.Vector2(-direc.y, direc.x); C = p-direc*160
    H_ = int(hz); alt = (470+(H_-200)*.4-H_)/3
    
    linhas = (A-H_+1)//2
    d = 480*alt/(np.arange(linhas)*2+1)
    q = (np.arange(480)*2+1-480)/480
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
    tela.blit(pg.transform.scale(pg.surfarray.make_surface(piso),(960,linhas*2)),(0,H_))
    coisas = []
    def ver(x,y,tipo,dado=None):
        rel = pg.Vector2(x,y)-C; z = rel.dot(direc)
        if 40 < z < 1300:
            k = 480/z; sx = 480+rel.dot(lado)*k
            if -300 < sx < W+300: coisas.append((z,sx,H_+alt*k,k,tipo,dado))
    for x,y,tipo in enfeites:
        if abs(x-p.x)<750 and abs(y-p.y)<750: ver(x,y,tipo)
    for x,y,tipo,dado in props:
        if abs(x-p.x)<1200 and abs(y-p.y)<1200: ver(x,y,tipo,dado)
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
        def T(c,*v): pg.draw.polygon(tela,c,[(x+a*k,y+b*k) for a,b in v])
        def tom(c,f): return tuple(min(255,int(n*f)) for n in c)
        if tipo == "copa":
            R(-6,-45,12,45,(95,65,45)); O(0,-62,34,tom(dado,.75)); O(-10,-74,26,dado); O(8,-86,17,tom(dado,1.18))
        elif tipo == "pinho":
            R(-5,-30,10,30,(90,62,45))
            for j in range(3):
                l,b0 = 36-j*8, -24-j*27
                T(dado,(-l,b0),(0,b0-52),(0,b0)); T(tom(dado,.75),(0,b0),(0,b0-52),(l,b0))
        elif tipo == "gigante":
            R(-22,-150,44,150,(100,65,48))
            for a,b,r in ((-80,-170,60),(80,-170,60),(0,-200,85),(-45,-240,58),(50,-245,55),(0,-285,48)):
                O(a,b,r,(225,130,180)); O(a-12,b-14,r*.65,(245,170,210))
        elif tipo == "farol":
            R(-28,-170,28,170,(215,205,190)); R(0,-170,28,170,(170,160,150))
            T(dado,(-40,-170),(0,-250),(40,-170)); R(-9,-140,18,26,(90,120,160)); R(-11,-45,22,45,(95,65,55))
        elif tipo == "monte":
            c, t = dado
            forma = lambda cor,*v: T(cor,*[(a*t,b*t) for a,b in v])
            forma(c,(-120,0),(-55,-110),(0,-220),(0,0)); forma(tom(c,.7),(0,0),(0,-220),(48,-130),(125,0))
            if t == 1.0: forma((244,247,252),(-32,-156),(0,-220),(28,-155),(10,-168),(-4,-145),(-16,-164))
            if t > 1.5: forma((255,110,30),(-20,-188),(0,-220),(18,-187),(6,-120),(0,-170),(-10,-90))
        elif tipo == "monte_antigo":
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
    tela.blit(pg.transform.scale(original,(192,108)),(758,10))
    for n,(x,y) in enumerate(BAUS):
        if n not in S["baus"]: pg.draw.circle(tela,(230,170,50),(758+x*192//MW,10+y*108//MH),3)
    if not S["chefe"]: pg.draw.circle(tela,(230,80,80),(926,32),5)
    pg.draw.circle(tela,(255,255,255),(758+int(p.x)*192//MW,10+int(p.y)*108//MH),4)
    texto("Tab: invocar e trocar    M: mapa",15,A-28)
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
    if pg.key.get_pressed()[pg.K_m]:
        tela.blit(pg.transform.smoothscale(original,(W,540)),(0,30))
        pg.draw.circle(tela,(255,40,40),(int(p.x*W/MW),30+int(p.y*540/MH)),7)
    pg.display.flip()
