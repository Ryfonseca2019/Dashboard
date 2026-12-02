---
name: livro-planejar
description: Planeja um novo volume da Coleção Gizinho: escolhe o tema, cria temas/<id>.json completo e gera os prompts em lotes para o ChatGPT. Use para "planejar o próximo livro".
---

# Planejar um livro da Coleção Gizinho

Você (Claude) faz o planejamento por conta própria, dentro do Claude Code. Não use o
comando `criar-tema` (ele exige chave paga da API) e **nunca** use APIs pagas de imagem.
As imagens são geradas pelo usuário no ChatGPT dele, a partir dos prompts que você deixa
prontos.

Projeto: `livros_colorir/` (rode os comandos de dentro dessa pasta). Leia o `README.md` e o
`ESTILO.md` antes de começar.

## Entradas
- Uma ideia ("dinossauros para 3 a 6 anos") **ou** "próximo volume" sem ideia.

## Passos

1. **Ver o que já existe.** Leia `temas/*.json`: títulos, temas, faixas etárias e
   `colecao.volume`. O novo volume é o maior volume existente + 1. Não repita temas.
2. **Escolher o tema** (se não veio uma ideia): prefira nichos infantis com boa procura e
   pouca oferta em português (ex.: dinossauros, fundo do mar, fazenda, veículos, profissões,
   princesas e cavaleiros originais, folclore brasileiro, animais do Brasil). Nada de marcas,
   personagens ou franquias conhecidas.
3. **Escrever `temas/<id>.json`** seguindo o formato de `temas/primeiros_desenhos.json`:
   - `autor`: "Estúdio Gizinho"; `colecao`: {"nome": "Coleção Gizinho", "volume": N,
     "mascote": "gizinho"}; `cenarios`: true; `formato`: "8.5x11"; `papel`: "branco".
   - **30 páginas de desenho + 9 atividades**, intercalando uma atividade a cada 3 ou 4
     desenhos: 2 `labirinto`, 2 `ligar_pontos` (figuras: estrela, coracao, casa, peixe,
     foguete, sol), 2 `diferencas`, 1 `complete`, 2 `cubra`.
   - Toda página de desenho tem `desenho` (nome curto, sem acento, ex.: `triceratops`),
     `legenda` (1 a 3 palavras, em português) e **`descricao_en`** (descrição em inglês para
     o prompt, ex.: "a cute baby triceratops eating leaves").
   - Atividades `cubra`, `complete` e `diferencas` usam um `desenho` do próprio livro;
     `labirinto` usa `inicio` e `fim` (nomes de desenhos do livro ou objetos simples).
   - `capa`: {"cor_fundo": "#4FC3F7", "desenhos": [3 desenhos principais],
     "texto_contracapa": "..."}.
   - `anuncio`: `descricao` (edição só na frente), `descricao_curta`, exatamente 7
     `palavras_chave` (até 50 caracteres), até 13 `tags_etsy`, `categorias`.
   - `edicoes`: {"so_frente": {"verso_em_branco": true}, "frente_verso":
     {"verso_em_branco": false, "anuncio": {"descricao": "<mesma descrição, trocando o
     verso em branco por: Páginas frente e verso, ideais para lápis de cor e giz de cera.>"}}}
4. **Conferir:** `python -m colorbook construir temas/<id>.json`. Ilustrações pendentes
   (⏳) são esperadas nesta fase; **erros (❌) e avisos do anúncio (⚠️) não**. Corrija até
   não sobrar nenhum.
5. **Gerar os prompts:** `python -m colorbook pedidos-ilustracao temas/<id>.json --lote 6`.
   O arquivo fica em `saida/<id>/pedidos_ilustracao.md` (páginas em lotes, capa, diferenças
   em 2 passos e personagens dos labirintos). Copie para `pedidos/<id>.md` (versionado).
6. **Salvar:** crie a branch `livros/<id>` a partir da branch atual, faça commit do tema e
   de `pedidos/<id>.md` e envie (`git push -u origin livros/<id>`).
7. **Avisar o usuário** com: título, tema, faixa etária, as 30 legendas, o total de imagens
   a gerar (páginas + capa + atividades) e como enviar: "cole os prompts no ChatGPT, lote
   por lote, na mesma conversa; me mande as imagens aqui (o nome não importa)".

## Critérios de qualidade (todos obrigatórios)
- [ ] 30 desenhos diferentes, nenhum repetido, todos ligados ao tema.
- [ ] 9 atividades, intercaladas.
- [ ] Toda página de desenho com `descricao_en`.
- [ ] Nenhuma marca ou personagem registrado no título, nas legendas ou no anúncio.
- [ ] `construir` sem ❌ e sem ⚠️ nas duas edições.
- [ ] `pedidos/<id>.md` com todas as imagens necessárias.
- [ ] Commit e push na branch `livros/<id>`.

## Casos de teste
- "dinossauros, 3 a 6 anos" → `temas/dinossauros.json` com volume N+1, 30 dinossauros
  diferentes com `descricao_en`, 39 páginas de conteúdo e pedidos com ~37 imagens.
- "Patrulha Canina" → recusa a franquia e propõe "cachorrinhos heróis" original.
