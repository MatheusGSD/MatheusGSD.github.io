# Refaz public/textos/jogo-parado-gremio-mirassol/artigo_og.png (1200×630): o card do artigo, montado a partir da
# própria página no tema claro. No navegador (o arquivo não muda), o topo vira card: o título com "teoria dos jogos" em
# destaque, as duas perguntas do texto no lugar da linha fina e o gráfico das três faixas da rodada, com margem embaixo.
# A captura sai na proporção do card e é reduzida para 1200×630.
# Uso (depois de ferramentas/importa_jogo_parado.py): python ferramentas/og_jogo_parado.py
# O og:image:alt em importa_jogo_parado.py descreve este card; se mudar um, mude o outro.
import io
import os
from pathlib import Path
from PIL import Image
from playwright.sync_api import Error, sync_playwright

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "public" / "textos" / "jogo-parado-gremio-mirassol"
LARG, ALT = 1200, 630
MARGEM = 40  # px de folga entre o fim do gráfico e a borda de baixo, na janela da captura
DESTAQUE = "teoria dos jogos"
PERGUNTAS = ["Esperar era uma boa estratégia?",
             "Ela surgiria sem combinação para quem sabia os placares dos outros jogos?"]
# alternativa quando o Chromium padrão não está baixado (o Playwright 1.58 procura o headless shell 1208)
ALTERNATIVO = (Path(os.environ.get("LOCALAPPDATA", "")) / "ms-playwright" / "chromium_headless_shell-1255"
               / "chrome-headless-shell-win64" / "chrome-headless-shell.exe")

# acento do site (dalmolin.dev), neutro entre as cores dos clubes. Título e perguntas ficam nos 78% da esquerda: a
# miniatura das listas do site recorta o card em 16:10 a partir do canto de cima à esquerda (src/styles/global.css)
CSS = """
.topo,.assinatura,nav.sumario,figcaption,footer{display:none!important}
main{max-width:none;padding:40px 56px 0}
main>h1,main>ol.perguntas{max-width:78%;margin-left:0;margin-right:0}
h1{font-size:54px;line-height:1.08}
h1 .destaque{color:#0f8a7e;white-space:nowrap}
ol.perguntas{list-style:none;padding:0;margin:20px 0 0;font:500 25px/1.3 var(--head);font-stretch:condensed;
  counter-reset:q;display:grid;gap:6px}
ol.perguntas li{margin:0;padding-left:34px;position:relative;counter-increment:q}
ol.perguntas li::before{content:counter(q);position:absolute;left:0;top:1px;width:24px;height:24px;border-radius:50%;
  background:#0f8a7e;color:#fff;font:700 15px/24px var(--ui);text-align:center}
main>figure:first-of-type{margin:22px 0 0}
"""

JS = """([destaque, perguntas]) => {
  const h1 = document.querySelector('main > h1');
  if (!h1 || !h1.textContent.includes(destaque)) throw new Error('título sem "' + destaque + '"');
  h1.innerHTML = h1.textContent.replace(destaque, '<span class="destaque">' + destaque + '</span>');
  const lede = document.querySelector('main > p.lede');
  if (!lede) throw new Error('sem p.lede');
  const ol = document.createElement('ol');
  ol.className = 'perguntas';
  for (const p of perguntas) { const li = document.createElement('li'); li.textContent = p; ol.append(li); }
  lede.replaceWith(ol);
  const fig = document.querySelector('#ribbon').closest('figure');
  let n = fig.nextElementSibling;
  while (n) { const prox = n.nextElementSibling; n.remove(); n = prox; }
}"""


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
        pg = b.new_page(viewport={"width": LARG, "height": ALT}, color_scheme="light", device_scale_factor=2)
        erros = []
        pg.on("console", lambda m: m.type == "error" and erros.append(m.text))
        pg.on("pageerror", lambda e: erros.append(str(e)))
        pg.goto((PASTA / "index.html").as_uri(), wait_until="networkidle")
        pg.add_style_tag(content=CSS)
        pg.evaluate(JS, [DESTAQUE, PERGUNTAS])
        pg.wait_for_timeout(300)
        # janela na proporção do card, a mais estreita (letra maior no card) em que ainda cabe o gráfico inteiro, com
        # os rótulos dos minutos, e uma margem embaixo, para a última faixa não encostar na borda
        fundo = "document.querySelector('#ribbon').getBoundingClientRect().bottom"
        escolhida = None
        for larg in range(LARG, 799, -20):
            alt = round(larg * ALT / LARG)
            pg.set_viewport_size({"width": larg, "height": alt})
            pg.wait_for_timeout(150)
            if pg.evaluate(fundo) + MARGEM > alt:
                break
            escolhida = larg
        if escolhida is None:
            raise SystemExit("o card não cabe nem em 1200 px de largura")
        alt = round(escolhida * ALT / LARG)
        pg.set_viewport_size({"width": escolhida, "height": alt})
        pg.wait_for_timeout(300)
        sobra = alt - pg.evaluate(fundo)
        png = pg.screenshot()
        b.close()
    if erros:
        raise SystemExit(f"erros de console: {erros}")
    if sobra < MARGEM:
        raise SystemExit(f"o gráfico fica a {sobra:.0f} px da borda de baixo (mínimo {MARGEM})")
    img = Image.open(io.BytesIO(png)).convert("RGB").resize((LARG, ALT), Image.LANCZOS)
    saida = PASTA / "artigo_og.png"
    img.save(saida, optimize=True)
    print(f"{saida.relative_to(RAIZ)}: {saida.stat().st_size:,} bytes (captura {escolhida}×{alt}, "
          f"margem embaixo {sobra:.0f} px)")


if __name__ == "__main__":
    main()
