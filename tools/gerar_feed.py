"""Gera catalogo.csv (feed de produtos da Meta) a partir de cars.json.
Uso: python3 tools/gerar_feed.py  (rodar na raiz do repositório)"""
import csv, json
BASE = "https://www.milicar.com.br/"
cars = json.load(open("cars.json", encoding="utf-8"))
cols = ["id", "title", "description", "availability", "condition", "price", "sale_price", "link", "image_link", "additional_image_link", "brand", "google_product_category"]
with open("catalogo.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(cols)
    for c in cars:
        fotos = c.get("fotos") or []
        if not fotos or not c.get("preco"):
            continue  # a Meta exige imagem e preço
        nome = " ".join(x for x in [c["marca"], c["modelo"], c.get("versao", ""), str(c["ano"])] if x)
        partes = [nome + "."]
        if c.get("km"): partes.append(f'{c["km"]:,} km.'.replace(",", "."))
        if c.get("cambio"): partes.append(f'Câmbio {c["cambio"].lower()}.')
        if c.get("donos"): partes.append(c["donos"] + ".")
        if c.get("proc"): partes.append(c["proc"] + ".")
        if c.get("opc"): partes.append("Opcionais: " + c["opc"] + ".")
        if c.get("fipe") and c["fipe"] > c["preco"]:
            partes.append(f'R$ {c["fipe"] - c["preco"]:,} abaixo da FIPE.'.replace(",", "."))
        partes.append("Milicar, Porto Alegre.")
        extra = ",".join(BASE + x for x in fotos[1:10])
        w.writerow([c["id"], nome[:150], " ".join(partes)[:5000], "in stock", "used", f'{c["preco"]:.2f} BRL', "",
                    BASE + "#v-" + c["id"], BASE + (c.get("capa") or fotos[0]), extra, c["marca"], "Vehicles & Parts > Vehicles > Motor Vehicles > Cars, Trucks & Vans"])
print("ok")
