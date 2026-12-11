"""Ilustrações vindas de uma ferramenta de geração de imagens (qualquer uma).

Fluxo:
  1. python -m colorbook pedidos-ilustracao temas/x.json
       → saida/<id>/pedidos_ilustracao.md com um pedido (prompt) por desenho,
         já no padrão de livro de colorir para a idade do livro.
  2. Gere as imagens na ferramenta que preferir e salve cada uma com o nome do
     desenho que ela substitui (ex.: gato.png, dinossauro.png) numa pasta.
  3. python -m colorbook importar-ilustracoes pasta/ temas/x.json
       → limpa o traço de cada imagem e troca a página daquele desenho por ela.

A limpeza deixa a imagem com cara de página de colorir de verdade: preto e branco
puro, sem sujeira, contornos fechados, traço grosso o bastante para a idade e
áreas pequenas demais preenchidas de preto (mesma regra do auditor).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage

from .estilo import FATOR_AREA_IMAGEM, Perfil, perfil_do_tema

DPI_SAIDA = 300
PX_POR_PT = DPI_SAIDA / 72
PX2_POR_CM2 = (DPI_SAIDA / 2.54) ** 2

DESCRICOES_EN = {
    "sol": "a smiling sun", "gato": "a cute cat sitting", "cachorro": "a happy puppy",
    "coelho": "a bunny", "casa": "a little house", "flor": "a big flower",
    "arvore": "a tree", "tartaruga": "a turtle", "elefante": "a baby elephant",
    "dinossauro": "a friendly baby dinosaur", "carro": "a small car", "trem": "a toy train",
    "caracol": "a snail", "joaninha": "a ladybug", "borboleta": "a butterfly",
    "passarinho": "a little bird on a branch", "coruja": "an owl on a branch",
    "baloes": "three balloons", "sorvete": "an ice cream cone", "maca": "an apple",
    "peixe": "a fish", "polvo": "an octopus", "barco": "a sailboat", "sapo": "a frog",
    "pinguim": "a penguin", "foguete": "a rocket", "estrela": "a smiling star",
    "arco_iris": "a rainbow with clouds", "coracao": "a heart",
    "gato_dormindo": "a cat sleeping curled up on a cushion, with little Zzz letters",
}
BRINQUEDO_EN = {"bola": "playing with a ball", "osso": "with a bone", "cenoura": "holding a carrot",
                "balde": "next to a little sand bucket", "pipa": "with a kite",
                "flor": "next to a flower"}
ACESSORIO_EN = {"chapeu": "wearing a party hat", "laco": "wearing a bow", "coroa": "wearing a crown"}
CENARIO_EN = {
    "campo": "in a simple grassy meadow, with a cloud and the sun in the sky",
    "mar": "underwater with a few bubbles and seaweed",
    "mar_superficie": "on calm waves",
    "lago": "on a lily pad in a pond",
    "neve": "on snowy ground with a few snowflakes",
    "espaco": "in space with a planet and a few stars",
    "noite": "at night, with the moon and a few stars in the sky",
    "nenhum": "",
}


def _prompt(desenho: str, cena: str, perfil: Perfil, idade: str, pag: dict | None = None) -> str:
    pag = pag or {}
    assunto = pag.get("descricao_en") or DESCRICOES_EN.get(desenho, desenho.replace("_", " "))
    extras = [ACESSORIO_EN.get(pag.get("acessorio"), ""), BRINQUEDO_EN.get(pag.get("brinquedo"), "")]
    assunto = " ".join([assunto, *[e for e in extras if e]])
    detalhe = ("very simple, few large areas, extra thick outlines"
               if perfil.area_min_cm2 >= 0.5 else
               "moderate detail, medium-thick outlines")
    fundo = CENARIO_EN.get(cena, "")
    return (f"Children's coloring book page for ages {idade}: {assunto}"
            + (f", {fundo}" if fundo else "")
            + f". Cute friendly style, {detalhe}. Clean closed black outlines only, "
            "pure white background, no shading, no gray, no hatching, no text, no border, "
            "full-page composition in portrait orientation.")


def gerar_pedidos(arquivo_tema: Path, saida: Path, pular: set[str] | None = None,
                  lote: int = 0) -> Path:
    """Gera os pedidos de ilustração. `pular`: desenhos que já têm imagem.
    `lote`: agrupa os pedidos em lotes desse tamanho (0 = sem lotes)."""
    from .cenas import CENA_PADRAO

    tema = json.loads(arquivo_tema.read_text(encoding="utf-8"))
    perfil = perfil_do_tema(tema)
    idade = tema.get("faixa_etaria", "3 to 6").replace(" a ", " to ").replace(" anos", "")
    pasta = saida / tema.get("id", arquivo_tema.stem)
    pasta.mkdir(parents=True, exist_ok=True)
    vistos, linhas = set(), [
        f"# Pedidos de ilustração — {tema['titulo']}", "",
        "Gere cada imagem na ferramenta que preferir e salve com o nome indicado "
        "(ex.: `gato.png`). Depois rode `python -m colorbook importar-ilustracoes "
        f"PASTA {arquivo_tema}`.", "",
        "Dicas: peça formato retrato (proporção 3:4); gere 2 a 4 opções e escolha a mais "
        "simples; descarte imagens com texto, sombras ou cinza.", "",
    ]
    pular = pular or set()
    numero = 0
    for pag in tema["paginas"]:
        if (pag.get("tipo", "desenho") != "desenho" or pag["desenho"] in vistos
                or pag["desenho"] in pular):
            continue
        vistos.add(pag["desenho"])
        if lote and numero % lote == 0:
            linhas += [f"# Lote {numero // lote + 1}", ""]
        numero += 1
        cena = pag.get("cena") or (CENA_PADRAO.get(pag["desenho"], "nenhum")
                                   if tema.get("cenarios") else "nenhum")
        linhas += [f"## {numero}. {pag['desenho']}.png — {pag.get('legenda', '')}", "",
                   "```", _prompt(pag["desenho"], cena, perfil, idade, pag), "```", ""]
    linhas += _pedidos_capa_e_atividades(tema, idade, pular)
    destino = pasta / "pedidos_ilustracao.md"
    destino.write_text("\n".join(linhas), encoding="utf-8")
    return destino


ESTILO_EN = ("Cute friendly style, very simple, few large areas, extra thick outlines. "
             "Clean closed black outlines only, pure white background, no shading, no gray, "
             "no text, no border.")
EXTRAS_CENA = ["a butterfly", "a ball", "a flower pot", "a little bird", "a balloon",
               "a small tree", "a snail", "a toy car"]
ACESSORIOS_DIF = ["a bow on its head", "a party hat", "a crown", "a scarf"]


def _descricao(nome: str, tema: dict) -> str:
    for pag in tema["paginas"]:
        if pag.get("desenho") == nome and pag.get("descricao_en"):
            return pag["descricao_en"]
    return DESCRICOES_EN.get(nome, nome.replace("_", " "))


def _pedidos_capa_e_atividades(tema: dict, idade: str, pular: set[str]) -> list[str]:
    import random

    linhas: list[str] = []
    # Capa: os personagens principais do livro numa cena colorida, céu livre em cima.
    if "capa" not in pular and not tema.get("capa", {}).get("arte"):
        nomes = [p["desenho"] for p in tema["paginas"]
                 if p.get("tipo", "desenho") == "desenho"][:7]
        personagens = ", ".join(_descricao(n, tema).split(",")[0] for n in nomes)
        linhas += ["# Capa", "", "## capa.png (salve em temas/capas/ e me envie)", "", "```",
                   f"Children's coloring book COVER illustration, full color, for ages {idade}. "
                   f"A happy scene with these cute characters together: {personagens}. "
                   "Same style as simple coloring book pages: thick clean black outlines, flat "
                   "bright cheerful colors, no gradients, cute kawaii faces with big shiny eyes. "
                   "IMPORTANT: leave the TOP 40% of the image as open light-blue sky with only a "
                   "few small clouds (empty space for the title), and put all the characters in "
                   "the bottom 60%. NO text, no letters, no numbers, no logo, no border. "
                   "Portrait orientation, 3:4 aspect ratio, highest resolution possible.",
                   "```", ""]
    # Atividades: diferenças em 2 passos e personagens dos labirintos.
    rnd = random.Random(tema.get("id", "tema"))
    for pag in tema["paginas"]:
        if pag.get("tipo") == "diferencas":
            nome = pag["desenho"]
            extras = rnd.sample(EXTRAS_CENA, 3)
            acessorio = rnd.choice(ACESSORIOS_DIF)
            tem_a, tem_b = f"dif_{nome}_a" in pular, f"dif_{nome}_b" in pular
            if tem_a and tem_b:
                continue
            linhas += [f"# Diferenças: {nome}", ""]
            if not tem_a:
                linhas += [f"## dif_{nome}_a.png (passo 1)", "", "```",
                           f"Children's coloring book scene for ages {idade}: "
                           f"{_descricao(nome, tema)}, with {extras[0]}, {extras[1]} and "
                           f"{extras[2]}. {ESTILO_EN} Landscape orientation, 4:3 aspect ratio.",
                           "```", ""]
                passo2 = (f"Now create the EXACT same image, identical in every detail and "
                          f"position, with exactly 3 differences: 1) remove {extras[0]}, "
                          f"2) remove {extras[1]}, 3) give the main character {acessorio}.")
            else:
                # A cena A já existe (talvez com outros elementos): mudanças genéricas.
                passo2 = ("Now create the EXACT same image, identical in every detail and "
                          "position, with exactly 3 differences: remove one small object, remove "
                          "another small object, and add a small accessory to the main "
                          "character. Tell me which 3 changes you made.")
            linhas += [f"## dif_{nome}_b.png (passo 2, NA MESMA CONVERSA da cena A)", "", "```",
                       passo2 + " Keep everything else exactly the same, same style, same "
                       "framing.", "```", ""]
        if pag.get("tipo") == "labirinto":
            for ponta in ("inicio", "fim"):
                nome = pag.get(ponta)
                if not nome or f"lab_{nome}" in pular or f"lab_{nome}" in "".join(linhas):
                    continue
                linhas += [f"## lab_{nome}.png (personagem do labirinto)", "", "```",
                           f"Children's coloring book character for ages {idade}: "
                           f"{_descricao(nome, tema).split(',')[0]}, full body. Single character "
                           f"only, centered, NO background, NO ground, no scenery. {ESTILO_EN} "
                           "Square 1:1.", "```", ""]
    return linhas


def limpar_imagem(entrada: Path, saida: Path, perfil: Perfil) -> dict:
    """Transforma uma ilustração qualquer em página de colorir limpa (PNG 1 bit)."""
    img = ImageOps.exif_transpose(Image.open(entrada)).convert("L")
    # Trabalha em ~300 dpi para uma área útil de ~7 x 9 pol.
    escala = min(2100 / img.width, 2700 / img.height)
    if abs(escala - 1) > 0.05:
        img = img.resize((round(img.width * escala), round(img.height * escala)),
                         Image.LANCZOS)
    cinza = np.asarray(ImageOps.autocontrast(img, cutoff=1), dtype=np.uint8)

    # 1. Preto e branco: limiar de Otsu (separa traço do fundo automaticamente).
    hist = np.bincount(cinza.ravel(), minlength=256).astype(float)
    total, soma = hist.sum(), (np.arange(256) * hist).sum()
    melhor, limiar, peso_b, soma_b = 0.0, 128, 0.0, 0.0
    for t in range(256):
        peso_b += hist[t]
        if peso_b == 0 or peso_b == total:
            continue
        soma_b += t * hist[t]
        mb, mf = soma_b / peso_b, (soma - soma_b) / (total - peso_b)
        var = peso_b * (total - peso_b) * (mb - mf) ** 2
        if var > melhor:
            melhor, limiar = var, t
    # Histerese: um pixel cinza só vira traço se estiver ligado a um traço escuro de
    # verdade. Sombreados e manchas cinza soltas (comuns em imagens geradas) somem.
    fraco = cinza < limiar
    forte = cinza < min(limiar, 90)
    rotulos_fracos, _ = ndimage.label(fraco)
    com_nucleo = np.unique(rotulos_fracos[forte])
    tinta = np.isin(rotulos_fracos, com_nucleo[com_nucleo > 0])
    # Cinza "grosso" (preenchimento, não linha) também é sombreado, mesmo encostado
    # num contorno: some. Traço escuro (olhos, detalhes sólidos) não é afetado.
    medio = fraco & ~forte
    sombreado = ndimage.binary_opening(medio, structure=np.ones((7, 7)))
    sombreado = ndimage.binary_dilation(sombreado, iterations=2) & medio
    tinta &= ~sombreado

    # 2. Remove sujeira (pontinhos soltos).
    rot, n = ndimage.label(tinta)
    if n:
        tam = np.bincount(rot.ravel())
        minimo = 0.02 * PX2_POR_CM2
        tinta &= tam[rot] >= minimo

    # 3. Fecha falhas pequenas no contorno e engrossa o traço até o mínimo da idade.
    tinta = ndimage.binary_closing(tinta, structure=np.ones((5, 5)))
    alvo = perfil.traco_min_pt * PX_POR_PT * 1.3
    espessura = _espessura_mediana(tinta)
    engrossou = 0
    if espessura and espessura < alvo:
        engrossou = int(np.ceil((alvo - espessura) / 2))
        tinta = ndimage.binary_dilation(tinta, iterations=engrossou)

    # 4. Áreas pequenas demais para pintar viram preto sólido.
    fundo, n = ndimage.label(~tinta)
    preenchidas = 0
    if n:
        tam = np.bincount(fundo.ravel())
        borda = set(np.unique(np.concatenate([fundo[0], fundo[-1], fundo[:, 0], fundo[:, -1]])))
        pequenas = [i for i in range(1, n + 1)
                    if i not in borda
                    and tam[i] < perfil.area_min_cm2 * FATOR_AREA_IMAGEM * PX2_POR_CM2]
        preenchidas = len(pequenas)
        if pequenas:
            tinta |= np.isin(fundo, pequenas)

    # 5. Recorta a sobra branca e salva em 1 bit.
    linhas, colunas = np.where(tinta.any(axis=1))[0], np.where(tinta.any(axis=0))[0]
    if len(linhas):
        m = 20
        tinta = tinta[max(0, linhas[0] - m): linhas[-1] + m, max(0, colunas[0] - m): colunas[-1] + m]
    Image.fromarray(np.where(tinta, 0, 255).astype(np.uint8)).convert("1").save(
        saida, dpi=(DPI_SAIDA, DPI_SAIDA))
    return {"limiar": int(limiar), "espessura_px": espessura, "engrossou_px": engrossou,
            "areas_preenchidas": preenchidas}


def _espessura_mediana(tinta: np.ndarray) -> float:
    """Espessura típica do traço: o dobro da distância do esqueleto até a borda."""
    if not tinta.any():
        return 0.0
    dist = ndimage.distance_transform_edt(tinta)
    # Pixels "centrais" do traço: máximos locais da distância.
    centro = (dist == ndimage.maximum_filter(dist, size=3)) & tinta
    valores = dist[centro]
    return float(np.median(valores) * 2) if valores.size else 0.0


def gerar_pontilhado(entrada: Path, saida: Path, espaco_mm: float = 2.8,
                     raio_mm: float = 0.75, cinza: int = 95) -> Path:
    """Transforma uma ilustração limpa em versão pontilhada para cobrir com o lápis:
    pega a linha central de cada traço e espalha pontinhos cinza com espaçamento
    uniforme ao longo dela (o mesmo em retas e curvas)."""
    from PIL import ImageDraw
    from skimage.morphology import skeletonize

    img = Image.open(entrada).convert("L")
    tinta = np.asarray(img) < 128
    px_mm = DPI_SAIDA / 25.4
    espaco, raio = espaco_mm * px_mm, raio_mm * px_mm
    # Partes sólidas (olhos, nariz...) ficam preenchidas de cinza claro em vez de
    # virarem poucos pontinhos: assim o rosto continua reconhecível.
    traco = _espessura_mediana(tinta) or 1.2 * px_mm
    # Parte sólida = região bem mais grossa que o traço típico (olhos, nariz...).
    # Feito com distância até a borda (rápido mesmo com traço grosso).
    dist = ndimage.distance_transform_edt(tinta)
    raio_solido = traco * 1.3
    nucleo = dist > raio_solido
    solidos = (ndimage.distance_transform_edt(~nucleo) <= raio_solido) & tinta
    esqueleto = skeletonize(tinta & ~(ndimage.distance_transform_edt(~solidos) <= 6))

    # Escolha "gulosa" com grade: aceita um ponto se não houver outro a menos de `espaco`.
    pontos = np.argwhere(esqueleto)
    np.random.default_rng(7).shuffle(pontos)
    grade: dict[tuple[int, int], list[tuple[int, int]]] = {}
    aceitos = []
    for yy, xx in pontos:
        gy, gx = int(yy // espaco), int(xx // espaco)
        perto = False
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                for py, px in grade.get((gy + dy, gx + dx), ()):
                    if (py - yy) ** 2 + (px - xx) ** 2 < espaco ** 2:
                        perto = True
                        break
                if perto:
                    break
            if perto:
                break
        if not perto:
            grade.setdefault((gy, gx), []).append((yy, xx))
            aceitos.append((yy, xx))

    fundo = np.full(tinta.shape, 255, dtype=np.uint8)
    fundo[solidos] = 185
    saida_img = Image.fromarray(fundo)
    d = ImageDraw.Draw(saida_img)
    for yy, xx in aceitos:
        d.ellipse([xx - raio, yy - raio, xx + raio, yy + raio], fill=cinza)
    saida_img.save(saida, dpi=(DPI_SAIDA, DPI_SAIDA))
    return saida


def contar_diferencas(a: Path, b: Path, visualizacao: Path | None = None) -> int:
    """Conta as regiões que mudam entre duas versões da mesma cena (atividade
    "encontre as diferenças"). Tolera pequenos desalinhamentos do traço."""
    ia = np.asarray(Image.open(a).convert("L")) < 128
    ib = np.asarray(Image.open(b).convert("L")) < 128
    if ia.shape != ib.shape:
        ib = np.asarray(Image.open(b).convert("L").resize(ia.shape[::-1])) < 128
    tol = np.ones((9, 9))
    so_a = ia & ~ndimage.binary_dilation(ib, structure=tol)
    so_b = ib & ~ndimage.binary_dilation(ia, structure=tol)
    dif = ndimage.binary_closing(so_a | so_b, structure=np.ones((25, 25)))
    rotulos, n = ndimage.label(dif)
    tamanhos = np.bincount(rotulos.ravel())[1:]
    minimo = ia.size * 0.0004  # ruído de traço não conta como diferença
    if visualizacao is not None:
        vis = np.stack([np.where(ia, 0, 255)] * 3, -1).astype(np.uint8)
        vis[so_a] = (229, 57, 53)
        vis[so_b] = (30, 136, 229)
        Image.fromarray(vis).save(visualizacao)
    return int(sum(1 for t in tamanhos if t > minimo))


def _importar_atividades(pasta: Path, tema: dict, destino: Path, base: Path,
                         perfil: Perfil) -> list[str]:
    """Imagens de atividades em PASTA/atividades/:
       dif_NOME_a.png + dif_NOME_b.png  → página "diferencas" com desenho NOME
       lab_NOME.png                      → figura NOME na entrada/saída dos labirintos"""
    pasta_at = pasta / "atividades"
    if not pasta_at.is_dir():
        return []
    destino_at = destino / "atividades"
    destino_at.mkdir(parents=True, exist_ok=True)
    limpas, originais = {}, {}
    for arq in sorted(pasta_at.iterdir()):
        if arq.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            limpa = destino_at / f"{arq.stem}.png"
            limpar_imagem(arq, limpa, perfil)
            limpas[arq.stem], originais[arq.stem] = limpa, arq
    rel = lambda p: p.relative_to(base).as_posix()  # noqa: E731
    msgs = []
    for pag in tema["paginas"]:
        if pag.get("tipo") == "diferencas":
            nome = pag.get("desenho")
            a, b = limpas.get(f"dif_{nome}_a"), limpas.get(f"dif_{nome}_b")
            if a and b:
                esperado = {1: 3, 2: 5, 3: 7}[max(1, min(3, int(pag.get("nivel", 1))))]
                # Conta nas originais: os retoques da limpeza criariam falsas diferenças.
                n = contar_diferencas(originais[f"dif_{nome}_a"], originais[f"dif_{nome}_b"],
                                      destino_at / f"dif_{nome}_conferencia.png")
                pag["arquivo_a"], pag["arquivo_b"] = rel(a), rel(b)
                pag["qtd_diferencas"] = n
                ok = "✅" if n == esperado else "⚠️  REFAZER: esperado " + str(esperado)
                msgs.append(f"diferenças {nome}: {n} encontradas {ok}")
            elif a or b:
                msgs.append(f"diferenças {nome}: falta a imagem {'B' if a else 'A'}; "
                            "a página continua com o desenho em código")
        elif pag.get("tipo") == "labirinto":
            for lado in ("inicio", "fim"):
                figura = limpas.get(f"lab_{pag.get(lado)}")
                if figura:
                    pag[f"arquivo_{lado}"] = rel(figura)
            faltam = [pag.get(l) for l in ("inicio", "fim") if not pag.get(f"arquivo_{l}")]
            if faltam:
                msgs.append(f"labirinto: faltam as figuras {', '.join(faltam)}")
    return msgs


def importar(pasta: Path, arquivo_tema: Path) -> tuple[Path, list[str]]:
    """Limpa as imagens da pasta e cria um tema novo (<tema>_ilustrado.json) em que as
    páginas dos desenhos correspondentes usam as imagens. O tema original fica intacto."""
    tema = json.loads(arquivo_tema.read_text(encoding="utf-8"))
    perfil = perfil_do_tema(tema)
    destino = arquivo_tema.parent / "imagens" / tema.get("id", arquivo_tema.stem)
    destino.mkdir(parents=True, exist_ok=True)
    trocadas = []
    for arq in sorted(pasta.iterdir()):
        if arq.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
            continue
        nome = arq.stem
        limpa = destino / f"{nome}.png"
        info = limpar_imagem(arq, limpa, perfil)
        rel = limpa.relative_to(arquivo_tema.parent).as_posix()
        for i, pag in enumerate(tema["paginas"]):
            if pag.get("tipo", "desenho") == "desenho" and pag.get("desenho") == nome:
                tema["paginas"][i] = {"tipo": "imagem", "arquivo": rel,
                                      "legenda": pag.get("legenda"), "origem": nome}
        trocadas.append(f"{nome}: engrossou {info['engrossou_px']} px, "
                        f"{info['areas_preenchidas']} área(s) pequena(s) preenchida(s)")
    # Atividades que usam um desenho também passam a usar a ilustração importada:
    # "cubra" ganha a versão pontilhada; "complete" usa a ilustração cortada ao meio.
    for pag in tema["paginas"]:
        nome = pag.get("desenho")
        limpa = destino / f"{nome}.png"
        if pag.get("tipo") not in ("cubra", "complete") or not nome or not limpa.exists():
            continue
        if pag["tipo"] == "cubra":
            limpa = gerar_pontilhado(limpa, destino / f"{nome}_pontilhado.png")
            trocadas.append(f"{nome}: versão pontilhada para a página de cobrir")
        pag["arquivo"] = limpa.relative_to(arquivo_tema.parent).as_posix()
    trocadas += _importar_atividades(pasta, tema, destino, arquivo_tema.parent, perfil)
    tema["id"] = f"{tema.get('id', arquivo_tema.stem)}_ilustrado"
    novo = arquivo_tema.with_name(f"{arquivo_tema.stem}_ilustrado.json")
    if novo.exists():
        # Preserva ajustes feitos no tema ilustrado (ex.: capa com "imagem:gato").
        anterior = json.loads(novo.read_text(encoding="utf-8"))
        for chave in ("capa", "autor", "titulo", "subtitulo", "anuncio", "colecao", "edicoes"):
            if chave in anterior:
                tema[chave] = anterior[chave]
    novo.write_text(json.dumps(tema, ensure_ascii=False, indent=2), encoding="utf-8")
    return novo, trocadas
