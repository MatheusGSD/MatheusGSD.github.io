# Importa o artigo "Grêmio x Mirassol pela teoria dos jogos" para o site.
# A página é gerada fora daqui, no repositório público da análise (REPO abaixo; pagina.py → pagina/index.html). Este
# script só injeta os metadados do site no <head> (com um <style> curto para o que ele acrescenta), a assinatura logo
# abaixo da linha fina e um rodapé com os links de volta ao site e para o código; o resto da página fica igual, só com
# as quebras de linha em LF. Cada injeção se ancora num trecho que tem de aparecer uma única vez na origem; se a página
# mudar de estrutura e a âncora sumir, o script para com a mensagem e não grava nada.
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

REGISTRO = RAIZ / "src" / "content" / "textos" / f"{SLUG}.md"
# O título tem de ser o mesmo da origem (é a âncora do <title>); a descrição é a lede do registro (lida de REGISTRO).
TITULO = "Grêmio x Mirassol pela teoria dos jogos: esperar era a melhor resposta dos dois"
# acompanha o card feito por ferramentas/og_jogo_parado.py
IMAGEM_ALT = ("Card do artigo: o título \"Grêmio x Mirassol pela teoria dos jogos: esperar era a melhor resposta dos "
              "dois\", com \"teoria dos jogos\" em destaque; as duas perguntas, \"1. Esperar era uma boa estratégia?\" "
              "e \"2. Ela surgiria sem combinação para quem sabia os placares dos outros jogos?\"; e o gráfico dos três "
              "jogos da rodada em faixas paralelas, com os gols minuto a minuto e, na faixa da Arena, o trecho hachurado "
              "do gol do Grêmio ao apito.")

# o que a página não tem e o site acrescenta: assinatura e rodapé, com as variáveis e fontes da própria página
ESTILO = """<style>/* acrescentado por dalmolin.dev: assinatura e rodapé */
.assinatura{max-width:700px;margin:14px auto 0;font:15px/1.4 var(--ui);color:var(--mut)}
.assinatura a{color:var(--ink);font-weight:600;text-decoration:none}
.assinatura a:hover{color:var(--gre);text-decoration:underline}
footer.site{max-width:884px;margin:0 auto;padding:0 max(4.5vw,16px) 48px;font:14.5px/1.6 var(--ui);color:var(--mut)}
footer.site p{max-width:700px;margin:0 auto;padding-top:18px;border-top:1px solid var(--rule)}
</style>"""


def lede_do_registro():
    """A lede do registro do texto vira a description e o og/twitter:description, para os três dizerem o mesmo."""
    for linha in REGISTRO.read_text(encoding="utf-8").splitlines():
        if linha.startswith("lede: \"") and linha.endswith("\""):
            return linha[len("lede: \""):-1].replace('\\"', '"')
    sys.exit(f"não achei a linha lede: \"…\" em {REGISTRO.relative_to(RAIZ)}; nada foi gravado")


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def troca(html, velho, novo, onde):
    n = html.count(velho)
    if n != 1:
        sys.exit(f"âncora d{onde} não encontrada ({n} ocorrências de {velho[:80]!r}, esperava 1); "
                 "a estrutura da origem mudou, adapte o script; nada foi gravado")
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
    DESCRICAO = lede_do_registro()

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
     Não editar à mão: se a análise mudar, refazer com python ferramentas/importa_jogo_parado.py <origem> [--sha <hash>]. -->
""" + ESTILO
    html = troca(html, f"<title>{TITULO}</title>", cabeca, "o <title>")
    # assinatura logo abaixo da linha fina (o parágrafo .lede, que vem logo depois do <h1>)
    i = html.find('<p class="lede">')
    j = html.find("</p>", i)
    if i < 0 or j < 0 or html.count('<p class="lede">') != 1:
        sys.exit('âncora da assinatura não encontrada (esperava um único <p class="lede">…</p>); nada foi gravado')
    lede = html[i:j + 4]
    html = troca(html, lede, lede + '\n<p class="assinatura"><a href="/">Matheus Dalmolin</a></p>', "a assinatura")
    # rodapé no fim, fora do <main>: link de volta ao site e para o código
    html = troca(html, "</main>\n",
                 '</main>\n<footer class="site"><p><a href="/">Matheus Dalmolin</a> · '
                 f'<a href="/textos/">Outros projetos e textos</a> · <a href="{REPO}">Código e dados</a></p></footer>\n',
                 "o rodapé")

    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_bytes(html.encode("utf-8"))
    print(f"{DESTINO.relative_to(RAIZ)}: {len(html.encode('utf-8')):,} bytes (origem {sha[:12]}…, commit {commit})")


if __name__ == "__main__":
    main()
