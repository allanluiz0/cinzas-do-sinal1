import math
import pygame as pg
PELE, CALCA, BOTA, COURO = (214,162,128), (46,52,70), (62,42,32), (105,70,45)
def caminho(g):
    """Posição da mão e ângulo da espada ao longo do golpe (0 a 1)."""
    g = g*g*(3-2*g)
    chaves = (((48,30),-135), ((68,30),-75), ((86,48),-5), ((88,70),55))
    t = min(g*3, 2.999); i = int(t); f = t-i
    (a,aa),(b,bb) = chaves[i], chaves[i+1]
    return (a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f), math.radians(aa+(bb-aa)*f)

def humano(cor, passo, golpe, andando, u):
    """Herói visto de costas. u = pixels por unidade; golpe de 0 a 1, ou None."""
    tela = pg.Surface((int(130*u), int(130*u)), pg.SRCALPHA)
    def P(p): return (p[0]*u, p[1]*u)
    def tom(c, f): return tuple(max(0,min(255,int(v*f))) for v in c)
    def forma(c, *pts): pg.draw.polygon(tela, c, [P(p) for p in pts])
    def bola(c, p, r): pg.draw.circle(tela, c, P(p), r*u)
    def membro(c, a, b, ra, rb):
        dx,dy = b[0]-a[0], b[1]-a[1]; n = math.hypot(dx,dy) or 1
        nx,ny = -dy/n, dx/n
        forma(c,(a[0]+nx*ra,a[1]+ny*ra),(b[0]+nx*rb,b[1]+ny*rb),(b[0]-nx*rb,b[1]-ny*rb),(a[0]-nx*ra,a[1]-ny*ra))
        bola(c,a,ra); bola(c,b,rb)
    s = math.sin(passo) if andando else 0
    pg.draw.ellipse(tela,(0,0,0,70),(48*u,116*u,34*u,8*u))
    for lado,f in ((-1,s),(1,-s)):
        sobe = max(0,f)*5
        quadril, joelho, pe = (65+lado*5,70), (65+lado*6,93-sobe*.6), (65+lado*7,116-sobe)
        membro(tom(CALCA,1.1 if lado<0 else .85), quadril, joelho, 5.5, 4)
        membro(CALCA, joelho, pe, 4, 2.8)
        membro(BOTA, (pe[0],pe[1]-12), pe, 4.3, 3.8)
    # braço esquerdo, balançando
    om, cot, mao = (52,40), (47,55-s*2), (46,70-s*4)
    membro(tom(cor,.9), om, cot, 4.5, 3.5); membro(PELE, cot, mao, 3, 2); bola(PELE, mao, 2.6)
    # casaco
    forma(cor,(51,37),(60,34),(70,34),(79,37),(75,55),(72,66),(58,66),(55,55))
    forma(tom(cor,.75),(65,34),(79,37),(75,55),(72,66),(65,66))
    balanco = s*2
    forma(tom(cor,.9),(58,66),(65,66),(63,90),(53+balanco,87))
    forma(tom(cor,.65),(65,66),(72,66),(77+balanco,87),(67,90))
    pg.draw.line(tela,COURO,P((57,66)),P((73,66)),int(3.5*u))
    pg.draw.line(tela,COURO,P((53,39)),P((73,64)),int(2.5*u))
    # pescoço, cabeça e cabelo
    membro(PELE,(65,29),(65,35),3.4,3.8)
    bola(PELE,(57,23),1.8); bola(PELE,(73,23),1.8)
    cabelo = (58,38,28)
    bola(cabelo,(65,21),8.5)
    forma(cabelo,(57,21),(73,21),(72,30),(68,33),(65,29),(61,33),(58,30))
    pg.draw.arc(tela,(112,76,52),(59*u,14*u,11*u,12*u),.6,2.4,int(1.5*u))
    # braço direito e espada
    om = (78,40)
    if golpe is None:
        cot, mao, ang = (84,54+s*2), (86,68+s*3), math.radians(55)
    else:
        # corte diagonal: do alto à esquerda até embaixo à direita
        mao, ang = caminho(golpe)
        om = (76,40)
        cot = ((om[0]+mao[0])/2+4, (om[1]+mao[1])/2+6*(1-golpe))
        rastro = [caminho(max(0,golpe-.3)+i*min(golpe,.3)/8) for i in range(9)]
        if .2 < golpe < .95:
            ponta = [(m[0]+math.cos(a)*47, m[1]+math.sin(a)*47) for m,a in rastro]
            meio = [(m[0]+math.cos(a)*22, m[1]+math.sin(a)*22) for m,a in rastro]
            forma((255,246,200,120), *ponta, *meio[::-1])
    membro(cor, om, cot, 4.5, 3.5); membro(PELE, cot, mao, 3, 2.2)
    d = (math.cos(ang), math.sin(ang)); n = (-d[1], d[0])
    def em(c, l): return (mao[0]+d[0]*c+n[0]*l, mao[1]+d[1]*c+n[1]*l)
    forma((205,214,226), em(4,-2.2), em(40,-1.6), em(47,0), em(4,0))
    forma((140,150,168), em(4,0), em(47,0), em(40,1.6), em(4,2.2))
    membro((215,170,60), em(4,-5.5), em(4,5.5), 1.4, 1.4)
    membro(COURO, em(-5,0), em(3,0), 1.5, 1.5); bola((215,170,60), em(-6,0), 2)
    bola(PELE, mao, 2.8)
    return tela
