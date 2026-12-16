# core.py — núcleo do ARA 876 Visual Novels: roteiro por cenas e
# personagens, validação, estimativa de duração de leitura, fundos
# SVG procedurais determinísticos e gráfico de falas. Só stdlib.
import html
import random
import zlib

PALAVRAS_POR_MINUTO = 160   # leitura confortável de diálogo
SEGUNDOS_POR_CENA = 4       # transição + fundo + entrada de personagem
SEGUNDOS_POR_ESCOLHA = 6    # tempo de decidir

# Paletas dos fundos procedurais: (céu alto, céu baixo, astro, silhueta)
FUNDOS = {
    "praia": ("#7ec8e3", "#fdf0c0", "#ffd75e", "#2e7d9b"),
    "por-do-sol": ("#5b3a6e", "#f28c5a", "#ffb347", "#3a2340"),
    "floresta": ("#a8d8a8", "#e8f5d0", "#fff3a0", "#2f5d33"),
    "cidade": ("#2b3a5e", "#7a86b8", "#f5f0d0", "#141c30"),
    "escola": ("#bfe3f0", "#fdf6e0", "#ffd75e", "#7a5c2e"),
    "quarto": ("#e8cfa8", "#f7e8cc", "#f5b84d", "#8a5a30"),
    "cafe": ("#d9a05b", "#f7e0b8", "#ffe9a8", "#6e3f16"),
    "chuva": ("#5e7183", "#a8b8c4", "#dfe8ee", "#33424f"),
}


def _palavras(texto):
    return len(str(texto).split())


def validar_roteiro(roteiro):
    # Devolve lista de problemas estruturais (vazia = roteiro são).
    problemas = []
    if not isinstance(roteiro, dict):
        return ["roteiro deve ser um objeto JSON"]
    personagens = roteiro.get("personagens") or []
    fundos = roteiro.get("fundos") or []
    cenas = roteiro.get("cenas") or []
    if not cenas:
        problemas.append("roteiro sem cenas")
    ids = [c.get("id") for c in cenas if isinstance(c, dict)]
    for repetido in sorted({i for i in ids if ids.count(i) > 1}):
        problemas.append(f"id de cena repetido: {repetido!r}")
    inicio = roteiro.get("inicio") or (ids[0] if ids else None)
    if inicio not in ids:
        problemas.append(f"cena inicial {inicio!r} não existe")
    destinos = set()
    for cena in cenas:
        cid = cena.get("id")
        if cena.get("fundo") and fundos and cena["fundo"] not in fundos:
            problemas.append(f"cena {cid!r} usa fundo não declarado: {cena['fundo']!r}")
        falas = cena.get("falas") or []
        if not falas and not cena.get("final"):
            problemas.append(f"cena {cid!r} sem falas")
        for fala in falas:
            quem = fala.get("personagem")
            if quem and personagens and quem not in personagens:
                problemas.append(f"cena {cid!r}: personagem não declarado: {quem!r}")
            if not str(fala.get("texto", "")).strip():
                problemas.append(f"cena {cid!r}: fala vazia de {quem!r}")
        for escolha in cena.get("escolhas") or []:
            destinos.add(escolha.get("para"))
            if escolha.get("para") not in ids:
                problemas.append(
                    f"cena {cid!r}: escolha para cena inexistente: {escolha.get('para')!r}")
    # Órfãs: BFS a partir do início seguindo escolhas e o fluxo linear
    # (cena sem escolhas e não-final segue para a próxima da lista).
    alcancaveis = set()
    fila = [inicio] if inicio in ids else []
    mapa = {c.get("id"): c for c in cenas if isinstance(c, dict)}
    ordem = ids
    while fila:
        atual = fila.pop(0)
        if atual in alcancaveis or atual not in mapa:
            continue
        alcancaveis.add(atual)
        cena = mapa[atual]
        proximas = [e.get("para") for e in cena.get("escolhas") or []]
        if not proximas and not cena.get("final"):
            i = ordem.index(atual)
            if i + 1 < len(ordem):
                proximas = [ordem[i + 1]]
        fila.extend(p for p in proximas if p in mapa)
    for cid in ids:
        if cid not in alcancaveis:
            problemas.append(f"cena órfã (inalcançável): {cid!r}")
    if cenas and not any(c.get("final") for c in cenas):
        problemas.append("roteiro sem cena marcada como final")
    return problemas


def analisar(roteiro):
    # Parecer completo: duração estimada, falas por personagem, fundos.
    cenas = roteiro.get("cenas") or []
    por_personagem = {}
    fundos_usados = {}
    total_falas = 0
    total_palavras = 0
    total_escolhas = 0
    detalhes = []
    for cena in cenas:
        falas = cena.get("falas") or []
        palavras_cena = sum(_palavras(f.get("texto", "")) for f in falas)
        escolhas = cena.get("escolhas") or []
        segundos = (palavras_cena / PALAVRAS_POR_MINUTO * 60
                    + SEGUNDOS_POR_CENA + len(escolhas) * SEGUNDOS_POR_ESCOLHA)
        total_falas += len(falas)
        total_palavras += palavras_cena
        total_escolhas += len(escolhas)
        fundo = cena.get("fundo") or "quarto"
        fundos_usados[fundo] = fundos_usados.get(fundo, 0) + 1
        for fala in falas:
            quem = fala.get("personagem") or "Narração"
            registro = por_personagem.setdefault(quem, {"falas": 0, "palavras": 0})
            registro["falas"] += 1
            registro["palavras"] += _palavras(fala.get("texto", ""))
        detalhes.append({
            "id": cena.get("id"), "titulo": cena.get("titulo") or cena.get("id"),
            "fundo": fundo, "falas": len(falas), "palavras": palavras_cena,
            "escolhas": len(escolhas), "segundos": round(segundos, 1),
            "final": bool(cena.get("final")),
        })
    segundos_total = sum(d["segundos"] for d in detalhes)
    for registro in por_personagem.values():
        registro["participacao"] = (round(registro["falas"] / total_falas * 100, 1)
                                     if total_falas else 0.0)
    return {
        "titulo": roteiro.get("titulo") or "Sem título",
        "cenas": len(cenas),
        "falas": total_falas,
        "palavras": total_palavras,
        "escolhas": total_escolhas,
        "finais": [c.get("id") for c in cenas if c.get("final")],
        "duracao_segundos": round(segundos_total, 1),
        "duracao": formatar_duracao(segundos_total),
        "personagens": dict(sorted(por_personagem.items(),
                                   key=lambda kv: -kv[1]["falas"])),
        "fundos": dict(sorted(fundos_usados.items())),
        "detalhes": detalhes,
        "problemas": validar_roteiro(roteiro),
    }


def formatar_duracao(segundos):
    total = int(round(segundos))
    if total < 60:
        return f"{total}s"
    return f"{total // 60}min {total % 60:02d}s"


def fundo_svg(tipo, largura=820, altura=460):
    # Fundo procedural determinístico: mesma entrada, mesmo SVG.
    # A semente vem do nome do fundo (crc32), sem relógio nem rede.
    ceu_alto, ceu_baixo, astro, silhueta = FUNDOS.get(tipo, FUNDOS["quarto"])
    rng = random.Random(zlib.crc32(tipo.encode("utf-8")))
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        "<defs>",
        f'<linearGradient id="ceu" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{ceu_alto}"/>'
        f'<stop offset="1" stop-color="{ceu_baixo}"/></linearGradient>',
        "</defs>",
        f'<rect width="{largura}" height="{altura}" fill="url(#ceu)"/>',
    ]
    # Astro (sol ou lua) e nuvens/estrelas conforme o clima do fundo.
    ax, ay = rng.randint(90, largura - 90), rng.randint(56, 130)
    partes.append(f'<circle cx="{ax}" cy="{ay}" r="34" fill="{astro}" opacity="0.92"/>')
    if tipo in ("cidade", "por-do-sol", "chuva"):
        for _ in range(46):
            x, y = rng.randint(6, largura - 6), rng.randint(6, altura // 2)
            partes.append(f'<circle cx="{x}" cy="{y}" r="{rng.choice([1, 1, 2])}" '
                          f'fill="#ffffff" opacity="0.75"/>')
    else:
        for _ in range(5):
            x, y = rng.randint(40, largura - 120), rng.randint(36, 150)
            partes.append(f'<ellipse cx="{x}" cy="{y}" rx="{rng.randint(38, 70)}" '
                          f'ry="{rng.randint(12, 20)}" fill="#ffffff" opacity="0.55"/>')
    horizonte = int(altura * 0.72)
    if tipo in ("cidade", "escola", "cafe"):
        x = -10
        while x < largura:
            w = rng.randint(52, 110)
            h = rng.randint(70, 190)
            partes.append(f'<rect x="{x}" y="{horizonte - h + 60}" width="{w}" '
                          f'height="{h}" fill="{silhueta}"/>')
            for _ in range(rng.randint(3, 9)):
                jx = x + rng.randint(8, max(9, w - 16))
                jy = horizonte - h + 60 + rng.randint(10, max(11, h - 24))
                partes.append(f'<rect x="{jx}" y="{jy}" width="8" height="11" '
                              f'fill="#ffd75e" opacity="0.9"/>')
            x += w + rng.randint(4, 18)
    elif tipo == "floresta":
        for _ in range(16):
            x = rng.randint(0, largura)
            h = rng.randint(90, 210)
            partes.append(f'<polygon points="{x},{horizonte + 70} {x + 26},'
                          f'{horizonte + 70 - h} {x + 52},{horizonte + 70}" '
                          f'fill="{silhueta}" opacity="0.92"/>')
    elif tipo == "praia":
        partes.append(f'<rect y="{horizonte}" width="{largura}" '
                      f'height="{altura - horizonte}" fill="{silhueta}" opacity="0.85"/>')
        for _ in range(9):
            y = horizonte + rng.randint(10, altura - horizonte - 14)
            x = rng.randint(0, largura - 90)
            partes.append(f'<path d="M{x} {y} q22 -7 45 0 t45 0" fill="none" '
                          f'stroke="#ffffff" stroke-width="2.4" opacity="0.65"/>')
    elif tipo == "chuva":
        for _ in range(90):
            x, y = rng.randint(0, largura), rng.randint(0, altura - 40)
            partes.append(f'<line x1="{x}" y1="{y}" x2="{x - 7}" y2="{y + 26}" '
                          f'stroke="#e8f2f8" stroke-width="1.6" opacity="0.55"/>')
        partes.append(f'<rect y="{horizonte + 40}" width="{largura}" '
                      f'height="{altura - horizonte - 40}" fill="{silhueta}"/>')
    else:  # quarto e afins: janela com luz e chão de madeira
        partes.append(f'<rect x="{largura // 2 - 130}" y="52" width="260" height="240" '
                      f'fill="{ceu_baixo}" stroke="{silhueta}" stroke-width="10"/>')
        partes.append(f'<line x1="{largura // 2}" y1="52" x2="{largura // 2}" y2="292" '
                      f'stroke="{silhueta}" stroke-width="7"/>')
        partes.append(f'<rect y="{horizonte + 30}" width="{largura}" '
                      f'height="{altura - horizonte - 30}" fill="{silhueta}" opacity="0.75"/>')
    partes.append(f'<text x="18" y="{altura - 16}" font-family="Georgia,serif" '
                  f'font-size="14" fill="#ffffff" opacity="0.85">fundo procedural: '
                  f'{html.escape(tipo)}</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def grafico_svg(analise):
    # Barras de falas por personagem + duração por cena (determinístico).
    personagens = list(analise["personagens"].items())
    detalhes = analise["detalhes"]
    largura, altura = 820, 420
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#2b1d33"/>',
        f'<text x="48" y="42" font-family="Georgia,serif" font-size="22" '
        f'fill="#f7e8f0">Falas por personagem — {html.escape(analise["titulo"])}</text>',
    ]
    max_falas = max([r["falas"] for _, r in personagens], default=1)
    y = 76
    cores = ["#e88bb0", "#8bc7e8", "#f5c86e", "#9fe8b0", "#c7a8e8", "#e8a87a"]
    for i, (nome, registro) in enumerate(personagens):
        w = int(430 * registro["falas"] / max_falas)
        partes.append(f'<text x="48" y="{y + 16}" font-family="Georgia,serif" '
                      f'font-size="15" fill="#f7e8f0">{html.escape(nome)}</text>')
        partes.append(f'<rect x="210" y="{y}" width="{w}" height="20" rx="5" '
                      f'fill="{cores[i % len(cores)]}"/>')
        partes.append(f'<text x="{220 + w}" y="{y + 16}" font-family="Georgia,serif" '
                      f'font-size="14" fill="#f7e8f0">{registro["falas"]} falas '
                      f'({registro["participacao"]}%)</text>')
        y += 36
    y += 14
    partes.append(f'<text x="48" y="{y}" font-family="Georgia,serif" font-size="17" '
                  f'fill="#f7e8f0">Duração estimada por cena (total {analise["duracao"]})</text>')
    y += 16
    max_seg = max([d["segundos"] for d in detalhes], default=1)
    passo = 700 / max(1, len(detalhes))
    for i, d in enumerate(detalhes):
        h = int(96 * d["segundos"] / max_seg)
        x = 56 + i * passo
        partes.append(f'<rect x="{x:.0f}" y="{y + 100 - h}" width="{passo * 0.6:.0f}" '
                      f'height="{h}" rx="4" fill="#8bc7e8"/>')
        partes.append(f'<text x="{x + passo * 0.3:.0f}" y="{y + 118}" text-anchor="middle" '
                      f'font-family="Georgia,serif" font-size="11" fill="#d8c7e8">'
                      f'{html.escape(str(d["id"]))}</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


ROTEIRO_DEMO = {
    "titulo": "Cartas de Agosto",
    "inicio": "estacao",
    "personagens": ["Marina", "Theo", "Narração"],
    "fundos": ["por-do-sol", "cafe", "chuva", "praia"],
    "cenas": [
        {"id": "estacao", "titulo": "A estação, 18h12", "fundo": "por-do-sol",
         "falas": [
             {"personagem": "Narração", "texto": "O trem de agosto sempre chega atrasado, como se também tivesse medo do que traz."},
             {"personagem": "Marina", "texto": "Você veio. Eu ensaiei não vir umas quarenta vezes no caminho."},
             {"personagem": "Theo", "texto": "Eu contei as suas quarenta. Trouxe café para a quadragésima primeira."},
         ],
         "escolhas": [
             {"texto": "Aceitar o café e ficar", "para": "cafe"},
             {"texto": "Perguntar pela carta", "para": "chuva"},
         ]},
        {"id": "cafe", "titulo": "O café da esquina", "fundo": "cafe",
         "falas": [
             {"personagem": "Theo", "texto": "Guardei todas as suas cartas. Até a que você escreveu e não mandou."},
             {"personagem": "Marina", "texto": "Essa era para queimar, Theo."},
             {"personagem": "Theo", "texto": "Eu sei. Por isso guardei no bolso do casaco, longe do fogo."},
         ],
         "escolhas": [
             {"texto": "Ler a carta em voz alta", "para": "praia"},
             {"texto": "Guardar a carta de volta", "para": "chuva"},
         ]},
        {"id": "chuva", "titulo": "Chuva de verão", "fundo": "chuva",
         "falas": [
             {"personagem": "Narração", "texto": "A chuva de agosto não pede licença: entra pela conversa e senta entre os dois."},
             {"personagem": "Marina", "texto": "Se a gente correr, molha igual. Se ficar, pelo menos molha junto."},
         ],
         "escolhas": [
             {"texto": "Ficar na chuva", "para": "praia"},
         ]},
        {"id": "praia", "titulo": "A praia depois da chuva", "fundo": "praia",
         "falas": [
             {"personagem": "Theo", "texto": "Então é isso? Agosto, carta, café e chuva. Falta só o mar aprovar."},
             {"personagem": "Marina", "texto": "O mar já aprovou faz tempo. Quem demorou fui eu."},
             {"personagem": "Narração", "texto": "E a última carta de agosto, enfim, foi entregue em mãos."},
         ],
         "escolhas": [], "final": True},
    ],
}


def texto_demo():
    a = analisar(ROTEIRO_DEMO)
    linhas = [
        "ARA 876 Visual Novels — demo (dados fictícios)",
        f'"{a["titulo"]}": {a["cenas"]} cenas · {a["falas"]} falas · '
        f'{a["palavras"]} palavras · {a["escolhas"]} escolhas',
        f'duração estimada de leitura: {a["duracao"]} '
        f'({PALAVRAS_POR_MINUTO} ppm + transições e escolhas)',
        "Falas por personagem:",
    ]
    for nome, registro in a["personagens"].items():
        linhas.append(f'  {nome}: {registro["falas"]} falas '
                      f'({registro["participacao"]}%)')
    linhas.append("Cenas: " + " · ".join(
        f'{d["id"]} [{d["fundo"]}, {formatar_duracao(d["segundos"])}]'
        for d in a["detalhes"]))
    if a["problemas"]:
        linhas.append("Problemas do roteiro:")
        linhas.extend(f"  ! {p}" for p in a["problemas"])
    else:
        linhas.append("Roteiro são: sem órfãs, sem personagens ou fundos não declarados.")
    return "\n".join(linhas) + "\n"
