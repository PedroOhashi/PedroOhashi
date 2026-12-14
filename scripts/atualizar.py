#!/usr/bin/env python3
"""Gera assets/nuvem-diz.svg e assets/ceu.svg com os dados reais do GitHub."""
import json, os, urllib.request, datetime as dt

USUARIO = os.environ.get("GH_USER", "PedroOhashi")

FRASES = [
    "Today is the day to turn a bug into a learning opportunity.",
    "A small commit a day is worth more than a giant one a month.",
    "Making mistakes in your code is just the computer teaching you.",
    "First make it work, then make it look good.",
    "Every great idea begins with an empty file.",
    "Ask, test, break, fix, repeat.",
    "Code that you understand today is an act of kindness toward the Pedro of tomorrow.",
    "Slow and steady: your commit history will thank you.",
    "If things get stuck, take a breath and read the error message with care.",
    "Learning is the commit that never needs a revert.",
    "Today, the cloud is rooting for a green test.",
    "Small steps also lead to deployment.",
]

NUVEM = ('<symbol id="nuvem" viewBox="0 0 100 100"><g fill="#ffffff"><circle cx="50" cy="52" r="31"/>'
         '<circle cx="77" cy="52" r="17"/><circle cx="63.5" cy="75" r="17"/><circle cx="36.5" cy="75" r="17"/>'
         '<circle cx="23" cy="52" r="17"/><circle cx="36.5" cy="29" r="17"/><circle cx="63.5" cy="29" r="17"/></g>'
         '<ellipse cx="41" cy="52" rx="3.4" ry="6" fill="#0b0d26"/><ellipse cx="59" cy="52" rx="3.4" ry="6" fill="#0b0d26"/></symbol>')
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"


def carregar_dados():
    if os.environ.get("DADOS_JSON"):
        return json.load(open(os.environ["DADOS_JSON"], encoding="utf8"))
    consulta = """query($login:String!){user(login:$login){
      repositories(privacy:PUBLIC, ownerAffiliations:OWNER){totalCount}
      contributionsCollection{totalCommitContributions
        contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": consulta, "variables": {"login": USUARIO}}).encode(),
        headers={"Authorization": "bearer " + os.environ["GH_TOKEN"], "Content-Type": "application/json"})
    u = json.load(urllib.request.urlopen(req))["data"]["user"]
    dias = [[d["date"], d["contributionCount"]]
            for w in u["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return {"commits": u["contributionsCollection"]["totalCommitContributions"],
            "repos": u["repositories"]["totalCount"], "dias": dias}


def sequencia(dias):
    cont = {d: c for d, c in dias}
    dia = dt.date.today()
    if cont.get(dia.isoformat(), 0) == 0:
        dia -= dt.timedelta(days=1)
    n = 0
    while cont.get(dia.isoformat(), 0) > 0:
        n += 1
        dia -= dt.timedelta(days=1)
    return n


def svg_nuvem_diz(dados):
    frase = FRASES[dt.date.today().toordinal() % len(FRASES)]
    seq = sequencia(dados["dias"])
    tiles = [("commits no ano", str(dados["commits"])), ("repositórios", str(dados["repos"])),
             ("sequência", f"{seq} day" + ("" if seq == 1 else "s"))]
    out = [f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="830" height="200" viewBox="0 0 830 200" role="img" aria-label="A nuvem diz: {frase}">',
           f'<defs>{NUVEM}</defs>', '<rect width="830" height="200" rx="12" fill="#0f1230"/>',
           '<use href="#nuvem" x="24" y="24" width="76" height="76"/>',
           '<rect x="116" y="22" width="690" height="80" rx="12" fill="#1b1f4b" stroke="#7f77dd" stroke-width="0.5"/>',
           f'<g font-family="{SANS}">',
           '<text x="136" y="48" font-size="11" fill="#9a97e6">a nuvem diz · atualizado todo dia</text>',
           f'<text x="136" y="80" font-size="16" fill="#ffffff">{frase}</text>']
    for i, (rot, val) in enumerate(tiles):
        x = 24 + i * 264
        out.append(f'<rect x="{x}" y="124" width="254" height="56" rx="8" fill="#1b1f4b"/>'
                   f'<text x="{x+14}" y="146" font-size="11" fill="#9a97e6">{rot}</text>'
                   f'<text x="{x+14}" y="170" font-size="20" font-weight="500" fill="#ffffff">{val}</text>')
    out.append('</g></svg>')
    return "\n".join(out)


def svg_ceu(dados):
    dias = sorted((dt.date.fromisoformat(d), c) for d, c in dados["dias"])
    primeiro = dias[0][0]
    dom0 = primeiro - dt.timedelta(days=(primeiro.weekday() + 1) % 7)
    nao_zero = sorted(c for _, c in dias if c > 0)
    def nivel(c):
        if c == 0 or not nao_zero: return 0
        if c <= nao_zero[len(nao_zero)//3]: return 1
        if c <= nao_zero[2*len(nao_zero)//3]: return 2
        return 3
    cores = ["#e0defa", "#b9b6ff", "#7f77dd", "#534ab7"]
    cel = {}
    for d, c in dias:
        col = (d - dom0).days // 7
        lin = (d.weekday() + 1) % 7
        cel[(col, lin)] = cores[nivel(c)]
    ncol = max(c for c, _ in cel) + 1
    caminho = []
    for c in range(ncol):
        linhas = range(7) if c % 2 == 0 else range(6, -1, -1)
        caminho += [(c, l) for l in linhas if (c, l) in cel]
    T = len(caminho) + 8
    dur = round(T * 0.07, 2)
    x0 = (830 - (ncol * 14 - 3)) / 2
    y0 = 184
    out = [f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="830" height="318" viewBox="0 0 830 318" role="img" aria-label="Pedro Ohashi, estudante de programação curioso por IA, com gráfico de contribuições">',
           f'<defs>{NUVEM}</defs>', '<rect width="830" height="318" rx="12" fill="#f4f3ff"/>',
           '<circle cx="415" cy="58" r="38" fill="#14173a"/>',
           '<use href="#nuvem" x="383" y="26" width="64" height="64"/>',
           f'<g font-family="{SANS}" text-anchor="middle">',
           '<text x="415" y="128" font-size="20" font-weight="500" fill="#26215c">Pedro Ohashi</text>',
           '<text x="415" y="150" font-size="14" fill="#534ab7">estudante de programação · curioso por IA</text>',
           '<text x="415" y="302" font-size="11" fill="#7f77dd">gráfico de contribuições (animado com a cobrinha)</text></g>']
    for i, (c, l) in enumerate(caminho):
        base = cel[(c, l)]
        seq = ([("0", base)] if i > 0 else []) + [(i, "#14173a")] + [(i + k, "#26215c") for k in range(1, 5)] + [(i + 5, "#ffffff")]
        kt = ";".join("0" if t == "0" else f"{t / T:.5f}" for t, _ in seq)
        vl = ";".join(v for _, v in seq)
        out.append(f'<rect x="{x0 + c*14:.1f}" y="{y0 + l*14}" width="11" height="11" rx="2" fill="{base}">'
                   f'<animate attributeName="fill" calcMode="discrete" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" values="{vl}"/></rect>')
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    d = carregar_dados()
    os.makedirs("assets", exist_ok=True)
    open("assets/nuvem-diz.svg", "w", encoding="utf8").write(svg_nuvem_diz(d))
    open("assets/ceu.svg", "w", encoding="utf8").write(svg_ceu(d))
    print("ok:", d["commits"], "commits,", d["repos"], "repos,", len(d["dias"]), "dias")
