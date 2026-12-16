# cli.py — CLI do ARA 876 Visual Novels.
import argparse
import json
import sys

from . import __version__, core
from .server import PORTA_PADRAO, servir


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="ara876",
        description="ARA 876 Visual Novels — romances visuais do roteiro "
                    "à arte, 100% local.")
    p.add_argument("--version", action="version",
                   version=f"ARA 876 Visual Novels {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="roteiro fictício analisado")
    a = sub.add_parser("analisar", help="analisa um roteiro JSON")
    a.add_argument("roteiro")
    a.add_argument("--json", action="store_true", help="saída em JSON")
    f = sub.add_parser("fundo", help="gera um fundo procedural em SVG")
    f.add_argument("tipo", choices=sorted(core.FUNDOS))
    f.add_argument("arquivo", nargs="?", help="padrão: stdout")
    g = sub.add_parser("grafico", help="gráfico de falas e duração da demo")
    g.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
    s = sub.add_parser("serve", help="visual novel em 127.0.0.1:8760")
    s.add_argument("--porta", type=int, default=PORTA_PADRAO)
    args = p.parse_args(argv)

    if args.comando == "demo":
        print(core.texto_demo(), end="")
    elif args.comando == "analisar":
        with open(args.roteiro, encoding="utf-8") as fh:
            roteiro = json.load(fh)
        analise = core.analisar(roteiro)
        if args.json:
            print(json.dumps(analise, ensure_ascii=False, indent=2))
        else:
            print(f'"{analise["titulo"]}": {analise["cenas"]} cenas · '
                  f'{analise["falas"]} falas · {analise["palavras"]} palavras · '
                  f'duração estimada {analise["duracao"]}')
            for nome, registro in analise["personagens"].items():
                print(f'  {nome}: {registro["falas"]} falas '
                      f'({registro["participacao"]}%)')
            for problema in analise["problemas"]:
                print(f"  ! {problema}")
            if not analise["problemas"]:
                print("Roteiro são.")
    elif args.comando == "fundo":
        svg = core.fundo_svg(args.tipo)
        if args.arquivo:
            with open(args.arquivo, "w", encoding="utf-8") as fh:
                fh.write(svg)
            print(f"fundo {args.tipo} escrito em {args.arquivo}")
        else:
            sys.stdout.write(svg)
    elif args.comando == "grafico":
        with open(args.arquivo, "w", encoding="utf-8") as fh:
            fh.write(core.grafico_svg(core.analisar(core.ROTEIRO_DEMO)))
        print(f"gráfico escrito em {args.arquivo}")
    elif args.comando == "serve":
        servir(args.porta)
    else:
        p.print_help()
    return 0
