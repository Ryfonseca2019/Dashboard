---
name: livro-qa
description: Audita um livro da Coleção Gizinho antes de publicar (técnico, estético, textos e edições) e dá parecer APROVADO ou REPROVADO com o que refazer. Use antes de publicar.
---

# QA de um livro de colorir

Julgue; não corrija. Projeto: `livros_colorir/`. Entrada: um tema (normalmente o
`temas/<id>_ilustrado.json`) já construído em `saida/<id>/`.

## Verificações

1. **Construção e validação do KDP:** rode `python -m colorbook construir <tema>`.
   - Reprova se houver ❌ em qualquer edição.
   - Reprova se houver ⏳ (ilustração pendente): liste quais.
   - Reprova se houver ⚠️ no anúncio.
2. **Auditor técnico:** `python -m colorbook auditar <tema>`.
   - Aprova com média ≥ 85 e nenhuma página < 65 (`saida/<id>/qualidade.md`).
3. **Revisão estética (você mesmo, olhando as páginas):**
   - Gere as prévias: `pdftoppm -png -r 30 saida/<id>/so_frente/miolo.pdf <pasta>/p` e monte
     pranchas de 10 páginas para olhar (não leia página por página sem necessidade).
   - Para cada página de conteúdo, avalie: a figura bate com a legenda? estilo igual ao das
     outras páginas? algum defeito (membros a mais, objeto estranho, texto, cinza, traço
     falhado)? adequada à faixa etária?
   - Dê nota visual de 1 a 10 por página. Aprova com média ≥ 7,5 e nenhuma < 6.
   - Se houver chave da API (`COLORBOOK_ANTHROPIC_KEY` ou `ANTHROPIC_API_KEY`), pode usar
     `python -m colorbook revisar <tema>` como segunda opinião.
4. **Atividades:** diferenças com contagem conferida; labirintos com figuras na entrada e
   na saída; ligue os pontos legível; cubra o pontilhado com pontos visíveis.
5. **Capa:** abra `saida/<id>/so_frente/capa_frente.png` e `capa_miniatura.png`. O título
   precisa ler bem na miniatura, sem nada sobreposto a rostos de personagens.
6. **Textos:** `anuncio.md` das duas edições — título, autor "Estúdio Gizinho", 7
   palavras-chave, descrição coerente com a edição, declaração de conteúdo de IA.

## Saída
Escreva `saida/<id>/parecer.md` com:
- **APROVADO** ou **REPROVADO** no topo;
- tabela das verificações (ok / falhou + detalhe);
- lista do que refazer, com o prompt ajustado para o ChatGPT quando for imagem;
- notas: técnica média, visual média, páginas de cada edição.

## Casos de teste
- Volume 1 com as 4 imagens de atividade faltando → REPROVADO, listando lab_maca,
  lab_cachorro, lab_casa e dif_sapo_b como pendências.
- Livro com uma página em que a ilustração tem texto embutido → REPROVADO, apontando a
  página e pedindo para refazer com "no text, no letters".
