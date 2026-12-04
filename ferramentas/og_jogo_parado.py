# Refaz public/textos/jogo-parado-gremio-mirassol/artigo_og.png (1200×630): captura do topo do artigo no tema claro,
# dos placares da rodada até o fim do gráfico das três faixas, reduzida para o tamanho do card.
# Uso (depois de ferramentas/importa_jogo_parado.py): python ferramentas/og_jogo_parado.py
import io
import os
from pathlib import Path
from PIL import Image
from playwright.sync_api import Error, sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "public" / "textos" / "jogo-parado-gremio-mirassol"
LARG, ALT = 1200, 630
# alternativa quando o Chromium padrão não está baixado (o Playwright 1.58 procura o headless shell 1208)
ALTERNATIVO = (Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright" / "chromium_headless_shell-1255"
               / "chrome-headless-shell-win64" / "chrome-headless-shell.exe")


def abre(p):
    try:
        return p.chromium.launch()
    except Error as e:
        if "Executable doesn't exist" not in str(e) or not ALTERNATIVO.is_file():
            raise
        print(f"Chromium padrão ausente; usando {ALTERNATIVO.parent.parent.name}")
        return p.chromium.launch(executable_path=str(ALTERNATIVO))


def main():
    with sync_playwright() as p:
        b = abre(p)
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
