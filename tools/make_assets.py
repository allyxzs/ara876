#!/usr/bin/env python3
# Gera assets/print.png e assets/demo.gif (820x460) com PIL: a tela de
# visual novel em moldura de janela — céu de fim de tarde, silhueta da
# personagem e caixa de diálogo com a fala REAL da demo (parseada de
# `./bin/ara876 demo` para o rodapé). No GIF o texto avança fala a fala.
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
L, A = 820, 460
FD = "/usr/share/fonts/truetype/dejavu/"
FALAS = [
    ("Narração", "O trem de agosto sempre chega atrasado, como se também tivesse medo do que traz."),
    ("Marina", "Você veio. Eu ensaiei não vir umas quarenta vezes no caminho."),
    ("Theo", "Eu contei as suas quarenta. Trouxe café para a quadragésima primeira."),
    ("Marina", "O mar já aprovou faz tempo. Quem demorou fui eu."),
]

def fonte(nome, tam):
    try:
        return ImageFont.truetype(FD + nome, tam)
    except OSError:
        return ImageFont.load_default()

def quebrar(texto, largura=58):
    linhas, atual = [], ""
    for palavra in texto.split():
        if len(atual) + len(palavra) + 1 > largura:
            linhas.append(atual)
            atual = palavra
        else:
            atual = (atual + " " + palavra).strip()
    if atual:
        linhas.append(atual)
    return linhas

def cena(indice, rodape):
    img = Image.new("RGB", (L, A), (23, 14, 32))
    d = ImageDraw.Draw(img, "RGBA")
    # céu em faixas (pôr do sol procedural, como o fundo SVG)
    topo, base = (91, 58, 110), (242, 140, 90)
    for y in range(40, 420):
        t = (y - 40) / 380
        cor = tuple(int(topo[i] + (base[i] - topo[i]) * t) for i in range(3))
        d.line([30, y, L - 30, y], fill=cor)
    d.ellipse([610, 96, 682, 168], fill=(255, 179, 71))
    for x, h in [(30, 120), (110, 170), (200, 100), (560, 140), (660, 190), (740, 110)]:
        d.rectangle([x, 420 - h, x + 72, 420], fill=(58, 35, 64))
    # moldura de janela
    d.rounded_rectangle([18, 14, L - 18, A - 14], 14, outline=(74, 47, 79), width=12)
    d.rectangle([24, 20, L - 24, 52], fill=(74, 47, 79))
    for i, cor in enumerate([(232, 139, 176), (245, 200, 110), (159, 232, 176)]):
        d.ellipse([40 + i * 26, 30, 52 + i * 26, 42], fill=cor)
    d.text((140, 36), "Cartas de Agosto — ARA 876", font=fonte("DejaVuSans.ttf", 15),
           fill=(247, 232, 240), anchor="lm")
    # personagem (silhueta)
    cx = 410
    d.ellipse([cx - 42, 128, cx + 42, 222], fill=(242, 201, 168))
    d.pieslice([cx - 52, 104, cx + 52, 230], 180, 360, fill=(91, 58, 74))
    d.rectangle([cx - 52, 160, cx - 34, 286], fill=(91, 58, 74))
    d.rectangle([cx + 34, 160, cx + 52, 286], fill=(91, 58, 74))
    d.ellipse([cx - 22, 172, cx - 12, 184], fill=(43, 29, 51))
    d.ellipse([cx + 12, 172, cx + 22, 184], fill=(43, 29, 51))
    d.arc([cx - 14, 188, cx + 14, 208], 15, 165, fill=(176, 90, 110), width=3)
    d.polygon([(cx - 58, 420), (cx - 34, 268), (cx + 34, 268), (cx + 58, 420)],
              fill=(122, 74, 110))
    # caixa de diálogo
    nome, fala = FALAS[indice % len(FALAS)]
    d.rounded_rectangle([52, 330, L - 52, 428], 12, fill=(23, 14, 32, 232),
                        outline=(216, 168, 200), width=2)
    d.rounded_rectangle([74, 314, 74 + 26 + len(nome) * 10, 342], 13, fill=(232, 139, 176))
    d.text((88, 328), nome, font=fonte("DejaVuSans-Bold.ttf", 15), fill=(43, 29, 51),
           anchor="lm")
    y = 356
    for ln in quebrar(fala):
        d.text((78, y), ln, font=fonte("DejaVuSerif.ttf", 17), fill=(247, 232, 240))
        y += 24
    d.polygon([(L - 92, 404), (L - 74, 404), (L - 83, 416)], fill=(232, 139, 176))
    d.text((52, A - 24), rodape[:86], font=fonte("DejaVuSans.ttf", 12),
           fill=(184, 156, 200))
    return img

def main():
    saida = subprocess.run([str(RAIZ / "bin/ara876"), "demo"], capture_output=True,
                           text=True, cwd=RAIZ, check=True).stdout
    rodape = [ln for ln in saida.splitlines() if "duração" in ln][0]
    (RAIZ / "assets").mkdir(exist_ok=True)
    cena(1, rodape).save(RAIZ / "assets/print.png")
    quadros = [cena(i, rodape) for i in range(len(FALAS))]
    quadros[0].save(RAIZ / "assets/demo.gif", save_all=True,
                    append_images=quadros[1:], duration=1100, loop=0)
    print("assets gerados: print.png, demo.gif")

if __name__ == "__main__":
    main()
