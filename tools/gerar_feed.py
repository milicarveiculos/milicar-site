"""Gera catalogo.csv no formato de catálogo de VEÍCULOS da Meta a partir de cars.json.
Uso: python3 tools/gerar_feed.py  (rodar na raiz do repositório)
Carros sem foto, preço, km ou cor ficam de fora (campos obrigatórios da Meta)."""
import csv, json
BASE = "https://www.milicar.com.br/"
# Endereço onde os veículos ficam (pátio atual). Trocar pela loja da Av. Polônia na inauguração.
CIDADE = {"address": json.dumps({"addr1": "Rua Conde de Porto Alegre, 1203", "city": "Canoas", "region": "RS",
                                 "postal_code": "92110-120", "country": "BR"}, ensure_ascii=False),
          "latitude": "-29.9393", "longitude": "-51.1725"}
BODY = {"Hatch": "HATCHBACK", "Sedã": "SEDAN", "SUV": "SUV", "Picape": "TRUCK", "Moto": "OTHER"}
MAXIMG = 10
cars = json.load(open("cars.json", encoding="utf-8"))
cols = ["vehicle_id", "title", "description", "url", "make", "model", "year", "mileage.value", "mileage.unit",
        "body_style", "price", "exterior_color", "state_of_vehicle", "availability", "transmission", "trim",
        "dealer_name", "dealer_phone"] + list(CIDADE) + [f"image[{i}].url" for i in range(MAXIMG)]
fora = []
with open("catalogo.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for c in cars:
        fotos = c.get("fotos") or []
        falta = [n for n, v in [("foto", fotos), ("preço", c.get("preco")), ("km", c.get("km")), ("cor", c.get("cor")), ("ano", c.get("ano"))] if not v]
        if falta:
            fora.append(f'{c["id"]} (falta {", ".join(falta)})'); continue
        nome = " ".join(x for x in [c["marca"], c["modelo"], c.get("versao", ""), str(c["ano"] or "")] if x)
        p = [nome + "."]
        p.append(f'{c["km"]:,} km.'.replace(",", "."))
        if c.get("cambio"): p.append(f'Câmbio {c["cambio"].lower()}.')
        if c.get("donos"): p.append(c["donos"] + ".")
        if c.get("proc"): p.append(c["proc"] + ".")
        if c.get("opc"): p.append("Opcionais: " + c["opc"] + ".")
        if c.get("fipe") and c["fipe"] > c["preco"]:
            p.append(f'R$ {c["fipe"] - c["preco"]:,} abaixo da FIPE.'.replace(",", "."))
        p.append("Milicar, Porto Alegre. WhatsApp (51) 99894-8511.")
        row = {"vehicle_id": c["id"], "title": nome[:500], "description": " ".join(p)[:5000],
               "url": BASE + "#v-" + c["id"], "make": c["marca"], "model": c["modelo"], "year": c["ano"],
               "mileage.value": c["km"], "mileage.unit": "KM", "body_style": BODY.get(c.get("cat"), "OTHER"),
               "price": f'{c["preco"]} BRL', "exterior_color": c["cor"], "state_of_vehicle": "Used",
               "availability": "available", "transmission": c.get("cambio", "").replace("Automático", "Automatic"),
               "trim": c.get("versao", ""), "dealer_name": "Milicar", "dealer_phone": "+5551998948511", **CIDADE}
        imgs = [c["capa"]] if c.get("capa") else []
        imgs += [x for x in fotos if x not in imgs]
        for i, x in enumerate(imgs[:MAXIMG]): row[f"image[{i}].url"] = BASE + x
        w.writerow(row)
print("ok; fora do catálogo:", "; ".join(fora) or "nenhum")

# Mantém estoque.html (página em texto lida pelo agente do WhatsApp) junto com o feed.
import runpy
runpy.run_path(str(__import__("pathlib").Path(__file__).with_name("gerar_estoque.py")), run_name="__main__")
