# ARA 876 — Visual Novels

![demo](assets/demo.gif)

<img src="assets/logo.svg" width="96" alt="logo do ARA 876: janela de visual novel com caixa de diálogo">

> Romances visuais do roteiro à arte.

Agente local e privado para criar **visual novels**: roteiro por cenas,
personagens e fundos em JSON, **validação estrutural** (cenas órfãs,
personagens/fundos não declarados, escolhas para cenas inexistentes),
**estimativa de duração de leitura**, participação de falas de cada
personagem, **fundos SVG procedurais** em 8 climas (praia, pôr do sol,
floresta, cidade, escola, quarto, café, chuva) e uma **tela jogável**
em moldura de janela com a clássica caixa de diálogo.

## O que faz

- **Roteiro estruturado**: cenas com fundo, falas por personagem,
  escolhas que bifurcam e cenas marcadas como final; fluxo linear
  quando a cena não tem escolhas.
- **Validação**: ids repetidos, cena inicial inexistente, fundo ou
  personagem não declarado, fala vazia, destino de escolha quebrado,
  cena órfã (BFS pelo fluxo) e roteiro sem final.
- **Duração estimada**: palavras a 160 ppm + 4s de transição por cena
  + 6s por escolha — para saber se sua VN é um conto ou uma temporada.
- **Elenco em números**: falas, palavras e participação (%) de cada
  personagem; fundos usados e duração cena a cena.
- **Arte procedural**: fundos SVG determinísticos gerados por código
  (mesma entrada, mesmo arquivo) — sol, lua, estrelas, prédios com
  janelas acesas, chuva, ondas.
- **Tela jogável** em `127.0.0.1:8760`: clique para avançar o diálogo,
  escolhas no meio da tela, troca de fundo da cena e analisador de
  roteiro colando JSON.

## Demo (saída real, dados fictícios)

```text
ARA 876 Visual Novels — demo (dados fictícios)
"Cartas de Agosto": 4 cenas · 11 falas · 128 palavras · 5 escolhas
duração estimada de leitura: 1min 34s (160 ppm + transições e escolhas)
Falas por personagem:
  Marina: 4 falas (36.4%)
  Theo: 4 falas (36.4%)
  Narração: 3 falas (27.3%)
Cenas: estacao [por-do-sol, 30s] · cafe [cafe, 27s] · chuva [chuva, 20s] · praia [praia, 17s]
Roteiro são: sem órfãs, sem personagens ou fundos não declarados.
```

![print da tela de visual novel](assets/print.png)

![gráfico de falas e duração](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (só biblioteca padrão, zero dependências).

```sh
./bin/ara876 demo                              # roteiro fictício analisado
./bin/ara876 analisar exemplo/roteiro-demo.json
./bin/ara876 fundo praia fundo-praia.svg       # fundo procedural
./bin/ara876 grafico assets/grafico.svg        # falas × duração
./bin/ara876 serve                             # tela em http://127.0.0.1:8760
make check                                     # testes + gráfico byte a byte
```

## Formato do roteiro

```json
{"titulo": "Minha VN", "inicio": "a",
 "personagens": ["Ana"], "fundos": ["praia"],
 "cenas": [{"id": "a", "titulo": "Começo", "fundo": "praia",
   "falas": [{"personagem": "Ana", "texto": "O mar chamou."}],
   "escolhas": [], "final": true}]}
```

## API local

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara876","porta":8760}` |
| `GET /api/demo` | roteiro da demo + análise |
| `POST /api/analisar` | análise do roteiro enviado |
| `GET /api/fundo.svg?tipo=praia` | fundo procedural |
| `GET /api/grafico.svg` | gráfico da demo |

## Testes

```sh
make test   # unittest (núcleo, fundos/gráfico determinísticos, servidor)
```

## Privacidade

100% local: servidor só em `127.0.0.1`, sem rede externa, sem CDN, sem
telemetria. Seus roteiros e finais secretos ficam na sua máquina.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
