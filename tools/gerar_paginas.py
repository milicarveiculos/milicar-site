"""Gera uma página curta por carro em v/<id>/ para o link compartilhado.

O WhatsApp, o Instagram e o Facebook não executam JavaScript ao montar a prévia
do link, então cada carro precisa de uma página própria com título, descrição e
foto dele. Quem abre o link é levado na hora para o carro no site (#v-<id>).

Também gera img/og/<id>.jpg (1200x630) a partir da capa do carro.
Roda junto com gerar_estoque.py; pode rodar sozinho:
    python3 tools/gerar_paginas.py
"""
import html
import json
import shutil
from pathlib import Path

from PIL import Image, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
SITE = "https://www.milicar.com.br/"


def brl(v):
    return "R$ " + f"{v:,.0f}".replace(",", ".") if v else ""


def nome(c):
    return " ".join(str(x) for x in [c.get("marca"), c.get("modelo"), c.get("versao"), c.get("ano")] if x)


def imagem_og(c):
    origem = RAIZ / (c["fotos"][0] if c.get("fotos") else c["capa"])
    destino = RAIZ / "img" / "og" / f"{c['id']}.jpg"
    im = Image.open(origem).convert("RGB")
    w, h = im.size
    alvo = 1200 / 630
    if w / h > alvo:
        nw = int(h * alvo)
        x = (w - nw) // 2
        im = im.crop((x, 0, x + nw, h))
    elif w >= h:
        nh = int(w / alvo)
        y = int((h - nh) * 0.45)
        im = im.crop((0, y, w, y + nh))
    else:
        # foto em pé: mostra inteira sobre um fundo desfocado da própria foto
        fundo = im.resize((1200, int(1200 * h / w)), Image.LANCZOS)
        y = (fundo.height - 630) // 2
        fundo = fundo.crop((0, y, 1200, y + 630)).filter(ImageFilter.GaussianBlur(28))
        fundo = Image.eval(fundo, lambda v: int(v * 0.55))
        frente = im.resize((int(630 * w / h), 630), Image.LANCZOS)
        fundo.paste(frente, ((1200 - frente.width) // 2, 0))
        im = fundo
    im = im.resize((1200, 630), Image.LANCZOS)
    im.save(destino, quality=82)
    return f"img/og/{c['id']}.jpg"


def main():
    carros = json.loads((RAIZ / "cars.json").read_text(encoding="utf-8"))
    for pasta in (RAIZ / "v", RAIZ / "img" / "og"):
        shutil.rmtree(pasta, ignore_errors=True)
        pasta.mkdir(parents=True)
    for c in carros:
        img = imagem_og(c)
        titulo = nome(c) + (" · " + brl(c["preco"]) if c.get("preco") else "")
        partes = []
        if c.get("km") is not None:
            partes.append(f"{c['km']:,} km".replace(",", "."))
        if c.get("cambio"):
            partes.append(c["cambio"])
        if c.get("fipe") and c.get("preco") and c["fipe"] > c["preco"]:
            partes.append(brl(c["fipe"] - c["preco"]) + " abaixo da FIPE")
        partes.append("Milicar · Canoas/RS")
        desc = " · ".join(partes)
        destino = f"{SITE}#v-{c['id']}"
        url = f"{SITE}v/{c['id']}/"
        e = html.escape
        pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(titulo)} · Milicar</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(destino)}">
<meta property="og:type" content="product">
<meta property="og:url" content="{e(url)}">
<meta property="og:site_name" content="Milicar">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}{img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="pt_BR">
<meta name="twitter:card" content="summary_large_image">
<meta http-equiv="refresh" content="0; url={e(destino)}">
<script>location.replace({json.dumps(destino)});</script>
</head>
<body><p><a href="{e(destino)}">Ver {e(nome(c))} no site da Milicar</a></p></body>
</html>
"""
        pasta = RAIZ / "v" / c["id"]
        pasta.mkdir(parents=True, exist_ok=True)
        (pasta / "index.html").write_text(pagina, encoding="utf-8")
    print(f"páginas de compartilhamento geradas: {len(carros)}")


if __name__ == "__main__":
    main()
