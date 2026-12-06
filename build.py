#!/usr/bin/env python3
"""Gera as páginas estáticas do CologneDupes a partir de data/perfumes.json e data/site.json.

Uso (na pasta do repositório):
    python3 tools/build.py            # usa o "url" de data/site.json
    python3 tools/build.py --url https://o-teu-utilizador.github.io/o-teu-repo

Não precisa de instalar nada (só Python 3).
"""
import json, sys, shutil, html, datetime, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
def erro(msg):
    print("ERRO: " + msg)
    sys.exit(1)


def ler(nome):
    try:
        return json.loads((ROOT / nome).read_text(encoding="utf8"))
    except json.JSONDecodeError as ex:
        erro(f"{nome} tem um erro de escrita na linha {ex.lineno}, coluna {ex.colno}: {ex.msg}. Costuma ser uma vírgula a mais ou em falta, ou umas aspas por fechar.")


D = ler("data/perfumes.json")
S = ler("data/site.json")
if "--url" in sys.argv:
    S["url"] = sys.argv[sys.argv.index("--url") + 1]
URL = S["url"].rstrip("/")

F = {"doce": "Doces", "fresco": "Frescos", "floral": "Florais", "amadeirado": "Amadeirados", "especiado": "Especiados", "noite": "Noite",
     "trabalho": "Trabalho", "date": "Date", "dia": "Dia a dia"}
CAT = {"designer": "Designer", "nicho": "Nicho", "arabe": "Árabes"}
CATS = {"designer": "designer", "nicho": "nicho", "arabe": "arabes"}
PERF = {"feminino": "Feminino", "masculino": "Masculino", "unissexo": "Unissexo"}
PERFS = {"feminino": "mulher", "masculino": "homem", "unissexo": "unissexo"}
PERFT = {"feminino": "para mulher", "masculino": "para homem", "unissexo": "unissexo"}
PR = {"ate50": "Até €50", "50a100": "€50 a €100", "100a200": "€100 a €200", "200mais": "Mais de €200"}
PRS = {"ate50": "ate-50", "50a100": "50-a-100", "100a200": "100-a-200", "200mais": "mais-de-200"}
PRT = {"ate50": "até 50 euros", "50a100": "entre 50 e 100 euros", "100a200": "entre 100 e 200 euros", "200mais": "acima de 200 euros"}
OC = {"noite": "Noite", "date": "Date", "festa": "Festa", "dia": "Dia a dia", "trabalho": "Trabalho"}
e = lambda s: html.escape(str(s), quote=True)
_ids = set()
for _i, _p in enumerate(D, 1):
    _n = _p.get("nome", f"#{_i}")
    for _k in ("id", "marca", "nome", "notas", "tags", "ocasioes", "estacao", "descricao", "categoria", "perfil", "preco"):
        if _k not in _p or _p[_k] in ("", [], None):
            erro(f"o perfume {_n} não tem o campo '{_k}'.")
    if not all(c in "abcdefghijklmnopqrstuvwxyz0123456789" for c in _p["id"]):
        erro(f"o id '{_p['id']}' ({_n}) só pode ter letras minúsculas sem acentos e números, sem espaços.")
    if _p["id"] in _ids:
        erro(f"o id '{_p['id']}' está repetido: cada perfume precisa de um id único.")
    _ids.add(_p["id"])
    for _t in _p["tags"]:
        if _t not in F:
            erro(f"a tag '{_t}' de {_n} não existe. Tags válidas: {', '.join(F)}.")
    for _k, _v in (("categoria", CAT), ("perfil", PERF), ("preco", PR)):
        if _p[_k] not in _v:
            erro(f"o campo '{_k}' de {_n} tem o valor '{_p[_k]}', que não existe. Valores válidos: {', '.join(_v)}.")
    for _o in _p["ocasioes"]:
        if _o not in OC:
            erro(f"a ocasião '{_o}' de {_n} não existe. Ocasiões válidas: {', '.join(OC)}.")
BYID = {p["id"]: p for p in D}


def mix(L):
    """Alterna designer, nicho e árabes para as listas não ficarem só com uma categoria no topo."""
    G = {k: [p for p in L if p["categoria"] == k] for k in ("designer", "arabe", "nicho")}
    out = []
    while any(G.values()):
        for k in ("designer", "arabe", "nicho"):
            if G[k]:
                out.append(G[k].pop(0))
    return out
VERSION = datetime.date.today().isoformat()


def fraga(p):
    return "https://www.google.com/search?q=" + "site:fragrantica.com+" + (p["marca"] + " " + p["nome"]).replace(" ", "+").replace("&", "%26")


def analytics_tag():
    """Contador de visitas GoatCounter (sem cookies). Só entra se data/site.json tiver analytics.goatcounter preenchido."""
    c = str((S.get("analytics") or {}).get("goatcounter", "")).strip().lower()
    if not c:
        return ""
    if not re.fullmatch(r"[a-z0-9-]{2,40}", c):
        erro('data/site.json: "analytics.goatcounter" so pode ter letras minusculas, numeros e hifens (o codigo do teu GoatCounter).')
    return f'<script data-goatcounter="https://{c}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'


def page(depth, title, desc, path, body, extra_head="", noindex=False, root=None):
    r = root if root is not None else "../" * depth
    canon = f"{URL}/{path}"
    return f"""<!doctype html>
<html lang="pt-PT"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'<meta name="robots" content="noindex">' if noindex else f'<link rel="canonical" href="{e(canon)}">'}
<meta property="og:type" content="website"><meta property="og:locale" content="pt_PT">
<meta property="og:site_name" content="CologneDupes"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{URL}/assets/img/og.png"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0a0a0b">
<link rel="icon" href="{r}favicon.ico" sizes="any"><link rel="icon" type="image/png" href="{r}assets/img/icon-192.png">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon.png">
<link rel="preload" href="{r}assets/fonts/montserrat-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}assets/style.css?v={VERSION}">
{extra_head}
</head><body data-root="{r}">
<a class="skip" href="#main">Saltar para o conteúdo</a>
<header><div class="w"><a class="logo" href="{r}">COLOGNEDUPES</a><nav aria-label="Principal"><a href="{r}">Início</a><a href="{r}perfumes/">Perfumes</a><a href="{r}para/mulher/">Mulher</a><a href="{r}para/homem/">Homem</a><a href="{r}comunidade/">Comunidade</a><a href="{e(S['tiktok']['perfil'])}" target="_blank" rel="noopener">TikTok</a></nav></div></header>
<main class="w" id="main">
{body}
</main>
<footer><div class="w"><p>Descrições, vibes e ocasiões são opinião do CologneDupes. As notas são indicativas e podem variar entre versões: consulta o Fragrantica e confirma antes de comprar.</p>
<p>As faixas de preço são indicativas (frasco grande, preço de referência em lojas portuguesas) e mudam com promoções e tamanhos. Os perfis &ldquo;para mulher&rdquo;, &ldquo;para homem&rdquo; e &ldquo;unissexo&rdquo; seguem a forma como cada perfume é vendido: qualquer pessoa pode usar qualquer perfume.</p>
<p>Todas as marcas e nomes de produtos pertencem aos respetivos titulares. Este site é independente e não tem qualquer ligação às marcas mencionadas. Os perfumes aqui apresentados são fragrâncias próprias de cada marca, descritas pelas suas notas e ambiente.</p>
<p><a href="{r}privacidade/">Privacidade e aviso legal</a> · © CologneDupes</p></div></footer>
<script src="{r}assets/app.js?v={VERSION}" defer></script>
{analytics_tag()}
</body></html>"""


def card(p, r):
    notas = "".join(f'<span class="pill">{e(n)}</span>' for n in p["notas"][:3])
    tags = "".join(f'<span class="pill g">{F[t]}</span>' for t in [t for t in p["tags"] if t in F][:2])
    srch = e((p["marca"] + " " + p["nome"] + " " + " ".join(p["notas"]) + " " + " ".join(F[t] for t in p["tags"] if t in F) + " " + CAT[p["categoria"]] + " " + PERFT[p["perfil"]] + " " + PR[p["preco"]]).lower())
    return f'<a class="card" href="{r}perfumes/{p["id"]}/" data-s="{srch}"><small>{e(p["marca"])} · {CAT[p["categoria"]]}</small><h3>{e(p["nome"])}</h3><p class="np">{notas}</p><div>{tags}<span class="pill">{PERF[p["perfil"]]}</span><span class="pill">{PR[p["preco"]]}</span></div></a>'


def chips(cur, r):
    c = "".join(f'<a class="chip{" on" if cur == k else ""}" href="{r}vibe/{k}/">{v}</a>' for k, v in F.items())
    return f'<div class="chips"><a class="chip{" on" if cur is None else ""}" href="{r}perfumes/">Todos</a>{c}</div>' + filtros(cur, r)


def filtros(cur, r):
    g = lambda pre, M, S_: "".join(f'<a class="chip{" on" if cur == pre + k else ""}" href="{r}{pre.rstrip(":")}/{S_[k]}/">{v}</a>' for k, v in M.items())
    return (f'<div class="chips"><span class="n">Para:</span>{g("para:", {"feminino": "Mulher", "masculino": "Homem", "unissexo": "Unissexo"}, PERFS)}</div>'
            f'<div class="chips"><span class="n">Tipo:</span>{g("categoria:", CAT, CATS)}</div>'
            f'<div class="chips"><span class="n">Preço:</span>{g("preco:", PR, PRS)}</div>')


def related(p):
    sc = []
    for q in D:
        if q["id"] == p["id"]:
            continue
        s = 2 * len(set(q["tags"]) & set(p["tags"])) + len(set(q["ocasioes"]) & set(p["ocasioes"])) + (1 if q["estacao"] == p["estacao"] else 0)
        sc.append((-s, q["id"], q))
    sc.sort(key=lambda x: (x[0], x[1]))
    return [x[2] for x in sc[:3]]


def giscus_block(term):
    g = S.get("giscus", {})
    if not (g.get("repo") and g.get("repoId") and g.get("categoriaId")):
        return '<p class="n">Os comentários vão abrir em breve.</p>'
    return (f'<div id="gc" data-repo="{e(g["repo"])}" data-repo-id="{e(g["repoId"])}" data-cat="{e(g.get("categoria","Comentarios"))}" '
            f'data-cat-id="{e(g["categoriaId"])}" data-term="{e(term)}"><button class="btn p" id="gcb" type="button">Mostrar comentários</button>'
            '<p class="n">Ao mostrar, carrega-se o Giscus (GitHub). É preciso conta GitHub para comentar. Vê a página de privacidade.</p></div>')


def write(rel, content):
    f = ROOT / rel
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content, encoding="utf8")


# limpar páginas geradas
for d in ("perfumes", "vibe", "comunidade", "privacidade", "para", "categoria", "preco"):
    shutil.rmtree(ROOT / d, ignore_errors=True)

T = S["tiktok"]
# ---------- início
feat = ["libre", "sauvage", "br540", "khamrah", "cocomademoiselle", "yara"]
home = f"""<div class="hero"><h1>O perfume certo para <em>ti</em>,<br>em qualquer orçamento</h1>
<p>Designer, nicho e árabes, para mulher e homem. Notas, ocasião e faixa de preço de cada perfume, explicadas sem complicações.</p>
<a class="btn p" href="perfumes/">Ver perfumes</a><a class="btn" href="{e(T['perfil'])}" target="_blank" rel="noopener">Seguir no TikTok</a></div>
<section><h2>Último TikTok</h2><div class="tt" id="tt" data-video="{e(T.get('video',''))}"><div><small>NOVO NO TIKTOK{(' · ' + e(T['data'])) if T.get('data') else ''}</small><h3>{e(T['titulo'])}</h3><p>@colognedupes.pt</p></div>
<div class="act">{'<button class="btn" id="ttb" type="button">Ver aqui</button>' if T.get('video') else ''}<a class="btn p" href="{e(T.get('video') or T['perfil'])}" target="_blank" rel="noopener">Abrir no TikTok</a></div></div></section>
<section><h2>Perfume do dia</h2><div id="pdd" class="grid one"></div></section>
<section><h2>Descobre o teu perfume</h2><p class="n lead">Cinco perguntas rápidas. Nada é guardado.</p><div id="quiz" class="quiz"></div></section>
<section><h2>Explora</h2>{chips('', '')}</section>
<section><h2>Em destaque</h2><div class="grid">{''.join(card(BYID[i], '') for i in feat)}</div></section>
<section><h2>Comunidade</h2><p class="lead">Dúvidas, recomendações e descobertas de quem gosta de perfumes em Portugal.</p><a class="btn p" href="comunidade/">Entrar na comunidade</a></section>"""
write("index.html", page(0, "CologneDupes: perfumes para mulher e homem explicados", "Perfumes de designer, nicho e árabes para mulher e homem, com notas, ocasião e faixa de preço em Portugal.", "", home))

# ---------- listagem
body = f"""<section><h1 class="h2">Todos os perfumes</h1>{chips(None, '../')}
<label class="sr" for="q">Pesquisar</label><input id="q" type="search" placeholder="Pesquisar por nome, marca, nota ou preço…" autocomplete="off">
<p class="n" id="qn">{len(D)} perfumes</p>
<div class="grid" id="lista">{''.join(card(p, '../') for p in mix(D))}</div></section>"""
write("perfumes/index.html", page(1, "Todos os perfumes | CologneDupes", f"{len(D)} perfumes de designer, nicho e árabes, para mulher e homem, com notas, ocasião e faixa de preço.", "perfumes/", body))

# ---------- filtros
for k, v in F.items():
    L = mix([p for p in D if k in p["tags"]])
    body = f"""<section><h1 class="h2">Perfumes {v.lower()}</h1>{chips(k, '../../')}<p class="n">{len(L)} perfumes</p>
<div class="grid">{''.join(card(p, '../../') for p in L)}</div></section>"""
    write(f"vibe/{k}/index.html", page(2, f"Perfumes {v.lower()} | CologneDupes", f"{len(L)} perfumes na categoria {v.lower()}, com notas e ocasião.", f"vibe/{k}/", body))

# ---------- filtros: para quem, tipo, preço
FP = []
INTRO = {"designer": "Perfumes das grandes casas de moda e beleza, fáceis de encontrar nas perfumarias.",
         "nicho": "Casas de perfume mais pequenas e autorais, com ingredientes e ideias menos habituais.",
         "arabe": "Perfumes de casas do Médio Oriente, conhecidos pela intensidade e pelo preço acessível."}
for pre, M, S_, T_, key in (("para:", PERF, PERFS, PERFT, "perfil"), ("categoria:", CAT, CATS, None, "categoria"), ("preco:", PR, PRS, PRT, "preco")):
    for k, v in M.items():
        L = mix([p for p in D if p[key] == k])
        if key == "perfil":
            h = f"Perfumes {PERFT[k]}"; desc = f"{len(L)} perfumes {PERFT[k]}: designer, nicho e árabes, com notas, ocasião e faixa de preço."
            intro = "Seguimos a forma como cada perfume é vendido, mas qualquer pessoa pode usar qualquer perfume."
        elif key == "categoria":
            h = f"Perfumes {'de ' if k != 'arabe' else ''}{v.lower()}"; desc = f"{len(L)} perfumes {'de ' if k != 'arabe' else ''}{v.lower()} com notas, ocasião e faixa de preço."; intro = INTRO[k]
        else:
            h = f"Perfumes {PRT[k]}"; desc = f"{len(L)} perfumes {PRT[k]} para mulher e homem, com notas e ocasião."
            intro = "Faixa indicativa para o frasco grande. Os preços mudam com promoções: confirma sempre na loja."
        slug = f"{pre.rstrip(':')}/{S_[k]}/"
        body = f"""<section><h1 class="h2">{e(h)}</h1><p class="lead">{e(intro)}</p>{chips(pre + k, '../../')}<p class="n">{len(L)} perfumes</p>
<div class="grid">{''.join(card(p, '../../') for p in L)}</div></section>"""
        write(f"{slug}index.html", page(2, f"{h} | CologneDupes", desc[:155], slug, body))
        FP.append(slug)

# ---------- perfumes
for p in D:
    py = ""
    if p.get("piramide"):
        nm = {"topo": "Topo", "coracao": "Coração", "base": "Base"}
        py = "<h3>Pirâmide olfativa</h3>" + "".join(f'<p class="py"><b>{nm[k]}:</b> {e(" · ".join(v))}</p>' for k, v in p["piramide"].items())
    vibe = "".join(f'<span class="pill">{F[t]}</span>' for t in p["tags"] if t in ("doce", "fresco", "especiado")) or '<span class="pill">Versátil</span>'
    aviso = "Notas aproximadas: confirma no Fragrantica antes de comprar." if not p.get("verificado", True) else "Notas principais indicativas: confirma a pirâmide e as opiniões no Fragrantica."
    rel = "".join(card(q, "../../") for q in related(p))
    body = f"""<article class="det"><a class="back" href="../">Voltar aos perfumes</a><div class="m">{e(p['marca'])}</div><h1>{e(p['nome'])}</h1>
<p>{e(p['descricao'])}</p>
<div><a class="pill g" href="../../categoria/{CATS[p['categoria']]}/">{CAT[p['categoria']]}</a><a class="pill g" href="../../para/{PERFS[p['perfil']]}/">{PERF[p['perfil']]}</a><a class="pill g" href="../../preco/{PRS[p['preco']]}/">{PR[p['preco']]}</a></div>
<p class="n">Faixa de preço indicativa: confirma o preço atual na loja antes de comprar.</p><h3>Notas principais</h3><div>{''.join(f'<span class="pill g">{e(n)}</span>' for n in p['notas'])}</div>{py}
<p class="mt"><a class="btn" href="{e(fraga(p))}" target="_blank" rel="noopener">Ficha completa no Fragrantica</a></p><p class="n">{aviso}</p>
<h3>Vibe</h3><div>{vibe}</div><h3>Ocasiões</h3><div>{''.join(f'<span class="pill">{OC.get(o, o)}</span>' for o in p['ocasioes'])}</div>
<h3>Melhor altura do ano</h3><p>{e(p['estacao'][0].upper() + p['estacao'][1:])}.</p></article>
<section><h2>Comentários</h2>{giscus_block('perfume-' + p['id'])}</section>
<section><h2>Também podes gostar</h2><div class="grid">{rel}</div></section>"""
    ttl = f"{p['nome'].title()} de {p['marca'].title()}: notas, ocasião e preço | CologneDupes"
    write(f"perfumes/{p['id']}/index.html", page(2, ttl, p["descricao"][:155], f"perfumes/{p['id']}/", body))

# ---------- comunidade
body = f"""<section><h1 class="h2">Comunidade</h1><p class="lead">Conversa sobre perfumes em Portugal: dúvidas, recomendações, comparações e descobertas. Respeita as outras pessoas e não partilhes dados pessoais.</p>
{giscus_block('comunidade')}</section>"""
write("comunidade/index.html", page(1, "Comunidade | CologneDupes", "Fórum para quem gosta de perfumes em Portugal.", "comunidade/", body))

# ---------- privacidade
contacto = f'Contacto: <a href="mailto:{e(S["contacto"])}">{e(S["contacto"])}</a>.' if S.get("contacto") else "Contacto: através do perfil @colognedupes.pt no TikTok."
body = f"""<section class="det"><h1>Privacidade e aviso legal</h1>
<h3>O que este site recolhe</h3><p>Este site não usa cookies, não tem contas e não recolhe dados pessoais.{" Conta visitas de forma agregada com o GoatCounter, que não usa cookies nem guarda dados que identifiquem pessoas." if (S.get("analytics") or {}).get("goatcounter") else " Não recolhe estatísticas de visitas."} O teste &ldquo;Descobre o teu perfume&rdquo; corre no teu navegador e não guarda nada.</p>
<h3>Alojamento</h3><p>O site está alojado no GitHub Pages (GitHub, Inc.). O alojamento pode registar dados técnicos de ligação, como o endereço IP, para funcionamento e segurança. Consulta a declaração de privacidade do GitHub.</p>
<h3>Serviços de terceiros (só carregam se clicares)</h3><p><b>TikTok:</b> o vídeo incorporado só é carregado se carregares em &ldquo;Ver aqui&rdquo;. Ao fazê-lo, o TikTok pode colocar cookies e tratar dados segundo a sua política.</p>
<p><b>Comentários (Giscus / GitHub Discussions):</b> só carregam se carregares em &ldquo;Mostrar comentários&rdquo;. Para comentar é necessária uma conta GitHub e o comentário fica público, sob a política do GitHub. Podes pedir a remoção de um comentário teu.</p>
<p><b>Fragrantica:</b> os botões abrem uma pesquisa externa; não partilhamos nada com esse site.</p>
<h3>Comunidade</h3><p>Os comentários são da responsabilidade de quem os publica e podem ser moderados ou removidos, em especial se forem ofensivos, enganosos ou incluírem dados pessoais.</p>
<h3>Marcas e conteúdo</h3><p>Todas as marcas e nomes de produtos pertencem aos respetivos titulares. Este site é independente e não tem ligação, afiliação ou patrocínio de qualquer marca mencionada. As descrições são opinião editorial e as notas são indicativas. Confirma sempre a composição, as embalagens e as informações do vendedor antes de comprar.</p>
<h3>Contacto</h3><p>{contacto}</p></section>"""
write("privacidade/index.html", page(1, "Privacidade e aviso legal | CologneDupes", "Como este site trata dados e informações legais.", "privacidade/", body))

# ---------- 404
write("404.html", page(0, "Página não encontrada | CologneDupes", "Página não encontrada.", "404.html",
      f'<section class="hero"><h1>Esta página <em>não existe</em></h1><p>Pode ter mudado de sítio.</p><a class="btn p" href="{URL}/">Ir para o início</a> <a class="btn" href="{URL}/perfumes/">Ver perfumes</a></section>', noindex=True, root=URL + "/"))

# ---------- robots + sitemap
urls = ["", "perfumes/", "comunidade/", "privacidade/"] + [f"vibe/{k}/" for k in F] + FP + [f"perfumes/{p['id']}/" for p in D]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join(f"<url><loc>{URL}/{u}</loc><lastmod>{VERSION}</lastmod></url>\n" for u in urls) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n")
print("ok:", len(urls), "páginas;", URL)
