"""Gera as imagens do README do perfil.

    pip install fonttools uharfbuzz
    python perfil/gerar.py

O texto vira contorno porque o GitHub não carrega fontes dentro de um SVG.
Para mudar um texto ou uma cor, edite este arquivo e rode de novo.
"""

import random
import urllib.request
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

PASTA = Path(__file__).parent
CACHE = Path.home() / ".cache" / "perfil-fontes"
GOOGLE = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
FONTES = {
    "titulo": ("fraunces/Fraunces%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf", dict(wght=380, opsz=110, SOFT=60, WONK=0)),
    "texto": ("fraunces/Fraunces%5BSOFT%2CWONK%2Copsz%2Cwght%5D.ttf", dict(wght=400, opsz=28, SOFT=60, WONK=0)),
    "mono": ("geistmono/GeistMono%5Bwght%5D.ttf", dict(wght=420)),
}
TEMAS = {
    "escuro": dict(fundo="#15161B", ficha="#1C1E24", texto="#E6E3DD", suave="#9A978F", verde="#A8C5B0", linha="#3A3D45"),
    "claro": dict(fundo="#EDF1EC", ficha="#FFFFFF", texto="#22262A", suave="#5F645F", verde="#4C7A5B", linha="#BCC5BC"),
}


class Fonte:
    def __init__(self, caminho, eixos):
        CACHE.mkdir(parents=True, exist_ok=True)
        original = CACHE / caminho.split("/")[-1]
        if not original.exists():
            urllib.request.urlretrieve(GOOGLE + caminho, original)
        fixa = CACHE / ("-".join(f"{k}{v}" for k, v in eixos.items()) + "-" + caminho.split("/")[0] + ".ttf")
        if not fixa.exists():
            instantiateVariableFont(TTFont(original), eixos).save(fixa)
        self.tt = TTFont(fixa)
        self.glifos = self.tt.getGlyphSet()
        self.nomes = self.tt.getGlyphOrder()
        self.upem = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(fixa))))

    def desenhar(self, texto, x, y, corpo, cor, ancora="inicio", espaco=0):
        buf = hb.Buffer()
        buf.add_str(texto)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        e = corpo / self.upem
        largura = sum(p.x_advance * e + espaco for p in buf.glyph_positions) - espaco
        x -= {"inicio": 0, "meio": largura / 2, "fim": largura}[ancora]
        caneta = SVGPathPen(self.glifos, ntos=lambda n: f"{n:.1f}".rstrip("0").rstrip("."))
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            t = (e, 0, 0, -e, x + pos.x_offset * e, y - pos.y_offset * e)
            self.glifos[self.nomes[info.codepoint]].draw(TransformPen(caneta, t))
            x += pos.x_advance * e + espaco
        return f'<path fill="{cor}" d="{caneta.getCommands()}"/>'


F = {nome: Fonte(*dados) for nome, dados in FONTES.items()}


def svg(largura, altura, titulo, corpo, estilo):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {largura} {altura}" role="img">'
        f"<title>{titulo}</title><style>{estilo}</style>{corpo}</svg>\n"
    )


# ---------------------------------------------------------------- abertura


def abertura(c, celular):
    L, A = (400, 440) if celular else (760, 336)
    m = 28 if celular else 40
    f = [f'<rect width="{L}" height="{A}" rx="12" fill="{c["fundo"]}"/>']
    if celular:
        f.append(F["titulo"].desenhar("Evilis Glenio", m - 2, 84, 56, c["texto"], espaco=-1))
        for i, l in enumerate(["Construo sistemas que tiram", "trabalho manual das empresas."]):
            f.append(F["texto"].desenhar(l, m, 128 + i * 28, 21, c["texto"]))
        f.append(F["mono"].desenhar("Desenvolvedor full stack · Natal/RN", m, 190, 13, c["suave"]))
        topo, meio, fila, base = 246, 312, 200, 412
    else:
        f.append(F["titulo"].desenhar("Evilis Glenio", m - 3, 98, 72, c["texto"], espaco=-1.6))
        f.append(F["texto"].desenhar("Construo sistemas que tiram trabalho manual das empresas.", m, 140, 21, c["texto"]))
        f.append(F["mono"].desenhar("Desenvolvedor full stack · Natal/RN", m, 170, 12.5, c["suave"]))
        topo, meio, fila, base = 208, 248, 372, 314
    lado, vao, colunas = 13, 5, 5 if celular else 7
    x0 = L - m - colunas * (lado + vao) + vao
    cofre = x0 - 12

    # Muitas linhas soltas entram pela esquerda, viram uma fila e saem organizadas.
    sorte = random.Random(7)
    n, estilo, linhas, pontos = 7, [], [], []
    for i in range(n):
        y = topo + (base - 26 - topo) * i / (n - 1)
        d = f"M-10 {y:.1f}C{fila * .45:.0f} {y:.1f} {fila * .55:.0f} {meio} {fila} {meio}H{cofre}"
        linhas.append(f'<path d="{d}" fill="none" stroke="{c["linha"]}"/>')
        dur, atraso = 11 + sorte.random() * 4, -sorte.random() * 15
        estilo.append(f'.p{i}{{offset-path:path("{d}");animation:ir {dur:.1f}s {atraso:.1f}s linear infinite}}')
        pontos.append(f'<circle class="p p{i}" r="3" fill="{c["verde"]}"/>')
    f += linhas + pontos
    y0 = meio - (4 * lado + 3 * vao) / 2
    f.append(f'<circle cx="{fila}" cy="{meio}" r="5" fill="{c["fundo"]}" stroke="{c["verde"]}" stroke-width="1.5"/>')
    for col in range(colunas):
        for lin in range(4):
            vazio = col == colunas - 1 and lin > 0
            pinta = f'fill="none" stroke="{c["linha"]}"' if vazio else f'fill="{c["verde"]}" fill-opacity="{.28 + .5 * col / colunas:.2f}"'
            f.append(f'<rect x="{x0 + col * (lado + vao)}" y="{y0 + lin * (lado + vao)}" width="{lado}" height="{lado}" rx="2.5" {pinta}/>')
    f.append(F["mono"].desenhar("chega espalhado", m, base, 12, c["suave"]))
    f.append(F["mono"].desenhar("entra na fila", fila, base, 12, c["suave"], "meio"))
    f.append(F["mono"].desenhar("fica organizado", L - m, base, 12, c["suave"], "fim"))
    # Quem desativou animações no sistema vê o desenho parado, aqui e nas fichas.
    css = (
        ".p{opacity:0}@media (prefers-reduced-motion:no-preference){"
        "@keyframes ir{0%{offset-distance:0%;opacity:0}8%{opacity:1}92%{opacity:1}100%{offset-distance:100%;opacity:0}}"
        + "".join(estilo) + "}"
    )
    return svg(L, A, "Evilis Glenio, desenvolvedor full stack em Natal/RN", "".join(f), css)


# ------------------------------------------------------------------ fichas


def ficha(c, celular, titulo, para, desenho):
    L, A = (400, 156) if celular else (760, 96)
    f = [f'<path d="M0 8.5H{L}" stroke="{c["linha"]}"/>']
    f.append(F["texto"].desenhar(titulo, 0, 46 if celular else 50, 25, c["texto"], espaco=-.2))
    f.append(F["mono"].desenhar(para, 0, 70 if celular else 76, 12.5, c["suave"]))
    x, y = (6, 112) if celular else (436, 50)
    corpo, css = desenho(c, 388 if celular else 318)
    f.append(f'<g transform="translate({x} {y})">{"".join(corpo)}</g>')
    css = f".a{{opacity:0}}@media (prefers-reduced-motion:no-preference){{{css}}}"
    return svg(L, A, titulo, "".join(f), css)


def no(c, x, y=0, cheio=False):
    return f'<circle cx="{x:.0f}" cy="{y}" r="5" fill="{c["verde"] if cheio else c["fundo"]}" stroke="{c["verde"]}" stroke-width="1.5"/>'


def ponto(classe, c, y=0):
    return f'<circle class="a {classe}" cy="{y}" r="3.2" fill="{c["verde"]}"/>'


def rotulos(c, w, *nomes):
    xs = [0, w / 2, w - 12]
    anc = ["inicio", "meio", "fim"]
    return [F["mono"].desenhar(n, (-5, xs[1], w - 7)[i], 34, 12, c["suave"], anc[i]) for i, n in enumerate(nomes) if n]


def andar(nome, x0, x1, fim=100):
    """Ponto que anda de x0 a x1 e some; `fim` é o % do ciclo em que ele chega."""
    return (
        f"@keyframes {nome}{{0%{{transform:translateX({x0:.0f}px);opacity:0}}6%{{opacity:1}}"
        f"{fim - 5}%{{opacity:1}}{fim}%,100%{{transform:translateX({x1:.0f}px);opacity:0}}}}"
    )


def notas(c, w):
    b, m = w - 12, w / 2
    f = [f'<path d="M0 0H{b}" stroke="{c["linha"]}"/>', no(c, 0), no(c, m), no(c, b, cheio=True)]
    f += [ponto(f"n{i}", c) for i in range(3)] + rotulos(c, w, "SEFAZ", "fila", "cofre")
    css = andar("nota", 0, b) + "".join(f".n{i}{{animation:nota 9s {-3 * i}s linear infinite}}" for i in range(3))
    return f, css


def cobranca(c, w):
    b, m = w - 12, w / 2
    f = [f'<path d="M0 -10H{m - 20:.0f}L{m} 0H{b}M0 10H{m - 20:.0f}L{m} 0" fill="none" stroke="{c["linha"]}"/>']
    f += [no(c, 0, -10), no(c, 0, 10), no(c, m), no(c, b, cheio=True)]
    # O segundo aviso é igual ao primeiro: para no meio e não vira cobrança.
    f += [ponto("c1", c), ponto("c2", c)] + rotulos(c, w, "aviso repetido", "confere", "uma cobrança")
    passo = m - 20
    css = (
        f"@keyframes um{{0%{{transform:translate(0,-10px);opacity:0}}5%{{opacity:1}}35%{{transform:translate({passo:.0f}px,-10px)}}"
        f"40%{{transform:translate({m:.0f}px,0)}}75%{{opacity:1}}80%,100%{{transform:translate({b:.0f}px,0);opacity:0}}}}"
        f"@keyframes dois{{0%,12%{{transform:translate(0,10px);opacity:0}}17%{{opacity:1}}47%{{transform:translate({passo:.0f}px,10px);opacity:1}}"
        f"53%{{transform:translate({m:.0f}px,0);opacity:1}}62%,100%{{transform:translate({m:.0f}px,0);opacity:0}}}}"
        ".c1{animation:um 9s linear infinite}.c2{animation:dois 9s linear infinite}"
    )
    return f, css


def carteira(c, w):
    b, m = w - 12, w / 2
    f = [f'<path d="M0 0H{b}" stroke="{c["linha"]}"/>', no(c, 0), no(c, m)]
    f.append(f'<path d="M{b} -7L{b + 6} -3.5V3.5L{b} 7L{b - 6} 3.5V-3.5Z" fill="{c["verde"]}"/>')
    f += [ponto(f"m{i}", c) for i in range(3)] + [ponto("t", c)] + rotulos(c, w, "progresso no jogo", "carteira", "token")
    # O progresso vai se juntando na carteira e vira um token.
    css = andar("avanco", 0, m, 40) + "".join(f".m{i}{{animation:avanco 9s {.7 * i:.1f}s linear infinite}}" for i in range(3))
    css += (
        f"@keyframes token{{0%,58%{{transform:translateX({m:.0f}px);opacity:0}}62%{{opacity:1}}"
        f"92%{{opacity:1}}97%,100%{{transform:translateX({b:.0f}px);opacity:0}}}}.t{{animation:token 9s linear infinite}}"
    )
    return f, css


def lojas(c, w):
    b, f, css = w - 12, [], andar("loja", 0, w - 12)
    for i, y in enumerate((-12, 0, 12)):
        f += [f'<path d="M0 {y}H{b}" stroke="{c["linha"]}"/>', no(c, 0, y).replace('r="5"', 'r="4"'), no(c, b, y, True).replace('r="5"', 'r="4"')]
        f.append(ponto(f"l{i}", c, y))
        css += f".l{i}{{animation:loja {8 + 1.7 * i:.1f}s {-2.6 * i:.1f}s linear infinite}}"
    r = rotulos(c, w, "cada loja", "", "seus dados")
    return f + r, css


FICHAS = {
    "notas": ("Captura de notas fiscais", "para escritórios de contabilidade", notas),
    "cobranca": ("Cobrança por assinatura", "para a mesma plataforma", cobranca),
    "carteira": ("Carteira digital para alunos", "para uma edtech de jogos educativos", carteira),
    "gestao": ("Gestão para pequenos comércios", "Fenda, um SaaS em fase de MVP", lojas),
}

if __name__ == "__main__":
    for tema, cores in TEMAS.items():
        for celular in (False, True):
            fim = f"{'celular-' if celular else ''}{tema}.svg"
            (PASTA / f"abertura-{fim}").write_text(abertura(cores, celular))
            for nome, dados in FICHAS.items():
                (PASTA / f"{nome}-{fim}").write_text(ficha(cores, celular, *dados))
