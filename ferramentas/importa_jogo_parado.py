# Importa o artigo "o jogo parado de Grêmio 1 x 0 Mirassol" para o site.
# A página é gerada fora daqui, no repositório público da análise (REPO abaixo; pagina.py → pagina/index.html). Este
# script só injeta os metadados do site no <head> e os links de volta ao site e para o código (topo e rodapé); o resto
# da página fica igual, só com as quebras de linha em LF.
# Uso: python ferramentas/importa_jogo_parado.py <clone da análise>/pagina/index.html [--sha <SHA-256 aprovado>]
# Com --sha, recusa a origem se o hash for outro (o projeto pode estar no meio de uma edição). A origem tem de ser igual
# (a menos de CRLF/LF) à versão commitada no clone; esse commit vai para o comentário de origem no <head>.
# Grava public/textos/jogo-parado-gremio-mirassol/index.html (e nada fora do repositório; o clone só é lido).
import hashlib
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SLUG = "jogo-parado-gremio-mirassol"
DESTINO = RAIZ / "public" / "textos" / SLUG / "index.html"
URL = f"https://dalmolin.dev/textos/{SLUG}/"
REPO = "https://github.com/MatheusGSD/jogo-parado-gremio-mirassol"

TITULO = "Grêmio 1 x 0 Mirassol: teoria dos jogos do jogo parado"
DESCRICAO = ("Do gol do Cruzeiro, aos 68', até o apito, esperar era a cada instante a melhor resposta do Grêmio "
             "e também a do Mirassol. Um modelo de teoria dos jogos mostra por que, quanto valia e quem pagou.")
IMAGEM_ALT = ("Topo do artigo: os placares finais da 38ª rodada (Grêmio 1 x 0 Mirassol, Cruzeiro 3 x 2 Internacional, "
              "Santos 4 x 0 Botafogo), o título \"Ninguém precisou combinar o jogo parado da Arena\", o subtítulo, "
              "que diz que esperar era a cada instante a melhor resposta do Grêmio e também a do Mirassol, e o "
              "gráfico dos três jogos em faixas paralelas, com os gols minuto a minuto e, na faixa da Arena, o trecho "
              "hachurado do gol do Grêmio ao apito.")


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def troca(html, velho, novo):
    n = html.count(velho)
    if n != 1:
        sys.exit(f"esperava 1 ocorrência, achei {n}: {velho[:80]!r}")
    return html.replace(velho, novo)


def git(pasta, *args):
    r = subprocess.run(["git", "-C", str(pasta), *args], capture_output=True)
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} falhou em {pasta}: {r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout


def commit_da_origem(origem, lf):
    """Último commit do clone que mexeu na origem, desde que a origem (já em LF) seja igual a ele. Só lê o clone."""
    raiz = Path(git(origem.parent, "rev-parse", "--show-toplevel").decode().strip()).resolve()
    rel = origem.resolve().relative_to(raiz).as_posix()
    commit = git(raiz, "log", "-1", "--format=%h", "--", rel).decode().strip()
    if not commit:
        sys.exit(f"{rel} não tem commit no clone {raiz}; nada foi gravado")
    if git(raiz, "show", f"{commit}:{rel}") != lf:
        sys.exit(f"a origem difere de {commit}:{rel}; só se importa versão commitada; nada foi gravado")
    return commit


def main():
    args = sys.argv[1:]
    esperado = None
    if len(args) == 3 and args[1] == "--sha":
        esperado = args[2].lower()
    elif len(args) != 1:
        sys.exit("uso: python ferramentas/importa_jogo_parado.py <index.html gerado por pagina.py> [--sha <SHA-256>]")
    origem = Path(args[0])
    bruto = origem.read_bytes()
    html = bruto.decode("utf-8")
    if '<html lang="pt-BR">' not in html:
        sys.exit('a origem não tem <html lang="pt-BR">')
    sha = hashlib.sha256(bruto).hexdigest()
    if esperado and sha != esperado:
        sys.exit(f"a origem tem SHA-256 {sha}, não o aprovado {esperado}; nada foi gravado")
    # a origem sai com CRLF; o repositório guarda LF (core.autocrlf), e o HTML lê os dois do mesmo jeito
    html = html.replace("\r\n", "\n")
    commit = commit_da_origem(origem, html.encode("utf-8"))
    img = URL + "artigo_og.png"

    cabeca = f"""<title>{esc(TITULO)} · Matheus Dalmolin</title>
<meta name="description" content="{esc(DESCRICAO)}">
<meta property="og:title" content="{esc(TITULO)}">
<meta property="og:description" content="{esc(DESCRICAO)}">
<meta property="og:url" content="{URL}">
<meta property="og:type" content="article">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="Matheus Dalmolin">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{esc(IMAGEM_ALT)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(TITULO)}">
<meta name="twitter:description" content="{esc(DESCRICAO)}">
<meta name="twitter:image" content="{img}">
<meta name="twitter:image:alt" content="{esc(IMAGEM_ALT)}">
<link rel="canonical" href="{URL}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<!-- Página do repositório {REPO} (pagina/index.html, gerada por pagina.py),
     commit {commit}, SHA-256 da origem {sha}.
     Não editar à mão: se a análise mudar, refazer com python ferramentas/importa_jogo_parado.py <origem> [--sha <hash>]. -->"""
    html = troca(html, f"<title>{TITULO}</title>", cabeca)
    # topo: assinatura com link para o site, no estilo da linha .meta que a página já tem
    html = troca(html, '<p class="meta">Teoria dos jogos', '<p class="meta"><a href="/">Matheus Dalmolin</a> · Teoria dos jogos')
    # rodapé: link de volta e link para o código, no estilo do rodapé da página
    html = troca(html, '<footer><div class="wrap">',
                 '<footer><div class="wrap"><p><a href="/">Matheus Dalmolin</a> · <a href="/textos/">Outros projetos e textos</a>'
                 f' · <a href="{REPO}">Código e dados</a></p>')

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_bytes(html.encode("utf-8"))
    print(f"{DESTINO.relative_to(RAIZ)}: {len(html.encode('utf-8')):,} bytes (origem {sha[:12]}…, commit {commit})")


if __name__ == "__main__":
    main()
