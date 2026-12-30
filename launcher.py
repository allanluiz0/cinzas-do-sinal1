import filecmp, os, sys, threading, subprocess, urllib.request, tkinter as tk
from tkinter import ttk, messagebox

# Cole aqui o link DIRETO do CinzasDoSinal.exe quando publicar o jogo.
URL = ""
AQUI = os.path.dirname(os.path.abspath(sys.executable if getattr(sys,"frozen",False) else __file__))
PASTA = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "CinzasDoSinal")
JOGO = os.path.join(PASTA, "CinzasDoSinal.exe")
LOCAL = os.path.join(AQUI, "CinzasDoSinal.exe")

estado = {"pct":0, "erro":None, "baixando":False}
def baixar():
    try:
        os.makedirs(PASTA, exist_ok=True)
        fonte = urllib.request.urlopen(URL, timeout=30) if URL else open(LOCAL, "rb")
        with fonte as f, open(JOGO+".parte","wb") as destino:
            total = int(f.headers.get("Content-Length",0)) if URL else os.path.getsize(LOCAL)
            feito = 0
            while bloco := f.read(65536):
                if feito == 0 and not bloco.startswith(b"MZ"):
                    raise ValueError("O link não entregou um programa .exe.")
                destino.write(bloco); feito += len(bloco)
                if total: estado["pct"] = feito*100/total
        if feito == 0 or (total and feito < total): raise ValueError("Download incompleto.")
        os.replace(JOGO+".parte", JOGO)
    except Exception as e:
        estado["erro"] = str(e)
    estado["baixando"] = False

remoto = {"tam":0}
def conferir():
    try:
        with urllib.request.urlopen(urllib.request.Request(URL, method="HEAD"), timeout=15) as r:
            remoto["tam"] = int(r.headers.get("Content-Length",0))
    except Exception:
        pass  # sem internet: apenas abre a versão instalada

def novo():
    if URL:
        return os.path.exists(JOGO) and remoto["tam"] > 0 and os.path.getsize(JOGO) != remoto["tam"]
    return os.path.exists(LOCAL) and os.path.exists(JOGO) and not filecmp.cmp(LOCAL,JOGO,shallow=False)

def clicar():
    if os.path.exists(JOGO) and not novo():
        subprocess.Popen([JOGO] + (["--tela-cheia"] if cheia.get() else [])); janela.destroy(); return
    if not URL and not os.path.exists(LOCAL):
        messagebox.showinfo("Cinzas do Sinal", "Deixe o CinzasDoSinal.exe na mesma pasta do launcher."); return
    estado.update(pct=0, erro=None, baixando=True)
    botao.config(state="disabled", text="Baixando...")
    threading.Thread(target=baixar, daemon=True).start()
    acompanhar()

def acompanhar():
    barra["value"] = estado["pct"]
    if estado["baixando"]: janela.after(100, acompanhar); return
    if estado["erro"]: messagebox.showerror("Falha no download", estado["erro"])
    atualizar()

def atualizar():
    botao.config(state="normal", text="Atualizar" if novo() else "Iniciar" if os.path.exists(JOGO) else "Baixar jogo")

janela = tk.Tk(); janela.title("Cinzas do Sinal"); janela.resizable(False, False)
c = tk.Canvas(janela, width=900, height=500, highlightthickness=0); c.pack()
for y in range(0,500,5):
    k = y/500
    c.create_rectangle(0,y,900,y+5, outline="", fill=f"#{int(45+190*k):02x}{int(40+100*k):02x}{int(95-20*k):02x}")
c.create_oval(520,230,700,410, fill="#ffd98a", outline="")
c.create_rectangle(0,340,900,500, fill="#1f6f8c", outline="")
for x,l,a in ((80,220,80),(420,130,45),(650,230,110)):
    c.create_polygon(x,345, x+l*.3,345-a, x+l*.55,345-a*.6, x+l*.75,345-a, x+l,345, fill="#24304a")
c.create_text(40,50, anchor="w", text="Cinzas do Sinal", fill="#fff3d6", font=("Trebuchet MS",36,"bold"))
c.create_rectangle(40,110,360,230, fill="#1d2433", outline="")
c.create_text(56,126, anchor="nw", width=290, fill="#eee8d8", font=("Trebuchet MS",11),
    text="Novidades\n\n• Cinco ilhas ligadas por pontes\n• Chefe: Colosso de Ferro-Velho\n• Baús e invocação de heróis")
barra = ttk.Progressbar(janela, length=560, maximum=100)
c.create_window(40,450, anchor="w", window=barra)
botao = tk.Button(janela, font=("Trebuchet MS",18,"bold"), bg="#f2b134", width=14, command=clicar)
c.create_window(860,450, anchor="e", window=botao)
cheia = tk.BooleanVar(value=True)
c.create_window(860,395, anchor="e", window=tk.Checkbutton(janela, text="Abrir em tela cheia", variable=cheia))
if URL:
    t = threading.Thread(target=conferir, daemon=True); t.start()
    def esperar():
        if t.is_alive(): janela.after(200, esperar)
        elif not estado["baixando"]: atualizar()
    janela.after(200, esperar)
atualizar(); janela.mainloop()
