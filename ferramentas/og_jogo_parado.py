# Refaz public/textos/jogo-parado-gremio-mirassol/artigo_og.png (1200×630): captura do topo do artigo no tema claro,
# dos placares da rodada até o fim do gráfico das três faixas, reduzida para o tamanho do card.
# Uso (depois de ferramentas/importa_jogo_parado.py): python ferramentas/og_jogo_parado.py
import io
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "public" / "textos" / "jogo-parado-gremio-mirassol"
LARG, ALT = 1200, 630


def main():
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1600, "height": 840}, color_scheme="light", device_scale_factor=2)
        erros = []
        pg.on("console", lambda m: m.type == "error" and erros.append(m.text))
        pg.on("pageerror", lambda e: erros.append(str(e)))
        pg.goto((PASTA / "index.html").as_uri(), wait_until="networkidle")
        # janela na proporção do card, alta o bastante para caber o gráfico inteiro (com os rótulos dos minutos)
        for _ in range(2):
            fim = pg.evaluate("document.querySelector('#ribbon').getBoundingClientRect().bottom") + 2
            alt = round(fim)
            pg.set_viewport_size({"width": round(alt * LARG / ALT), "height": alt})
            pg.wait_for_timeout(300)
        png = pg.screenshot()
        b.close()
    if erros:
        raise SystemExit(f"erros de console: {erros}")
    img = Image.open(io.BytesIO(png)).convert("RGB").resize((LARG, ALT), Image.LANCZOS)
    saida = PASTA / "artigo_og.png"
    img.save(saida, optimize=True)
    print(f"{saida.relative_to(RAIZ)}: {saida.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
