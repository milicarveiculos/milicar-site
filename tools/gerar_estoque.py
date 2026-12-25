"""Gera estoque.html: página estática (sem JavaScript) com todos os carros de cars.json.

Serve para robôs que não executam JavaScript, como o agente de IA do WhatsApp
Business e buscadores. Rodar sempre que cars.json mudar:
    python3 tools/gerar_estoque.py
"""
import html
import json
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SITE = "https://www.milicar.com.br/"


def brl(v):
    return "R$ " + f"{v:,.0f}".replace(",", ".") if v else ""


def km(v):
    return f"{v:,.0f}".replace(",", ".") + " km" if v else "a confirmar com o Matheus"


def e(t):
    return html.escape(str(t or ""))


def bloco(c):
    nome = " ".join(str(x) for x in [c['marca'], c['modelo'], c.get('versao', ''), c.get('ano')] if x)
    linhas = [
        ("Preço", brl(c.get("preco")) or "a confirmar com o Matheus"),
        ("Tabela FIPE", brl(c.get("fipe"))),
        ("Ano", c.get("ano")),
        ("Quilometragem", km(c.get("km"))),
        ("Câmbio", c.get("cambio")),
        ("Motor", c.get("motor")),
        ("Cor", c.get("cor")),
        ("Donos", c.get("donos")),
        ("Categoria", c.get("cat")),
        ("Opcionais", c.get("opc")),
        ("Procedência", c.get("proc")),
    ]
    if c.get("preco") and c.get("fipe") and c["fipe"] > c["preco"]:
        linhas.insert(2, ("Abaixo da FIPE", brl(c["fipe"] - c["preco"]) + " abaixo da tabela"))
    itens = "\n".join(f"<li><b>{e(k)}:</b> {e(v)}</li>" for k, v in linhas if v)
    link = f"{SITE}#v-{c['id']}"
    return (f'<article id="{e(c["id"])}">\n<h2>{e(nome)}</h2>\n<ul>\n{itens}\n'
            f'<li><b>Fotos e vídeo:</b> <a href="{link}">{link}</a></li>\n</ul>\n</article>')


def main():
    carros = json.loads((RAIZ / "cars.json").read_text(encoding="utf-8"))
    carros.sort(key=lambda c: c.get("preco") or 0, reverse=True)  # do mais caro ao mais barato
    hoje = date.today().strftime("%d/%m/%Y")
    lista = "\n".join(f"<li>{e(c['marca'])} {e(c['modelo'])} {e(c.get('versao',''))} {e(c.get('ano') or '')} – {brl(c.get('preco'))}</li>"
                      for c in carros)
    corpo = "\n\n".join(bloco(c) for c in carros)
    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Estoque Milicar – carros disponíveis</title>
<meta name="description" content="Lista completa dos veículos disponíveis na Milicar, com preço, km, opcionais e procedência.">
<link rel="canonical" href="{SITE}estoque.html">
<style>body{{font-family:system-ui,sans-serif;max-width:760px;margin:24px auto;padding:0 16px;color:#222;line-height:1.5}}h2{{margin-top:28px;border-top:1px solid #ddd;padding-top:16px}}</style>
</head>
<body>
<h1>Estoque Milicar – carros disponíveis</h1>
<p>Atualizado em {hoje}. São {len(carros)} veículos disponíveis. Só os carros desta lista estão à venda; um carro que não aparece aqui já foi vendido ou ainda não está liberado.</p>
<p>Milicar – compra, venda e troca de veículos seminovos com procedência. Aceitamos carro na troca (sem leilão, sinistro ou enchente) e fazemos financiamento. WhatsApp: (51) 99894-8511. Site: <a href="{SITE}">{SITE}</a></p>
<h2>Resumo</h2>
<ul>
{lista}
</ul>

{corpo}
</body>
</html>
"""
    (RAIZ / "estoque.html").write_text(pagina, encoding="utf-8")
    print(f"estoque.html gerado com {len(carros)} carros")
    import runpy
    runpy.run_path(str(RAIZ / "tools" / "gerar_paginas.py"), run_name="__main__")


if __name__ == "__main__":
    main()
