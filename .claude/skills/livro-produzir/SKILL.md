---
name: livro-produzir
description: Recebe as imagens geradas no ChatGPT para um livro da Coleção Gizinho, identifica cada uma, importa, monta as duas edições e chama o QA. Use quando o usuário enviar imagens.
---

# Produzir um livro a partir das imagens do ChatGPT

Projeto: `livros_colorir/`. O usuário gera as imagens no ChatGPT (sem API paga) e as envia no
chat, sem se preocupar com os nomes dos arquivos.

## Passos

1. **Descobrir o livro.** Se o usuário não disser, use o livro em andamento mais recente:
   o tema cujo `pedidos/<id>.md` ainda tem imagens faltando.
2. **Identificar cada imagem olhando para ela** e compará-la com os prompts de
   `pedidos/<id>.md`. Salve com o nome exato do pedido:
   - páginas → `ilustracoes_chatgpt/<id>/<desenho>.png`
   - diferenças → `ilustracoes_chatgpt/<id>/atividades/dif_<desenho>_a.png` / `_b.png`
     (A = com todos os objetos; B = a versão com as 3 mudanças)
   - labirinto → `ilustracoes_chatgpt/<id>/atividades/lab_<nome>.png`
   - capa → `temas/capas/<id>.png`
   Para o Volume 1 (`primeiros_desenhos`), a pasta é `ilustracoes_chatgpt/` direto.
   Se uma imagem não corresponder a nenhum pedido, ou estiver com texto, cinza ou
   sombreado forte, **não a use**: diga qual refazer.
3. **Importar:** `python -m colorbook importar-ilustracoes ilustracoes_chatgpt/<id> temas/<id>.json`.
   Isso cria `temas/<id>_ilustrado.json` (preserva capa, anúncio, edições e coleção já
   ajustados). Leia as mensagens: a contagem de diferenças precisa bater com o título;
   se aparecer "REFAZER", peça a cena B de novo, na mesma conversa da cena A.
4. **Capa:** se chegou a arte, ajuste `temas/<id>_ilustrado.json` →
   `capa.arte = "capas/<id>.png"` e
   `capa.subtitulo_capa = "Para <faixa> anos\nDesenhos grandes + atividades"`.
   Se a capa ainda não chegou, use `capa.desenhos = ["imagem:<desenho1>", ...]`.
5. **Construir:** `python -m colorbook construir temas/<id>_ilustrado.json`.
6. **QA:** use a skill `livro-qa` no tema ilustrado.
7. **Pedidos restantes:** `python -m colorbook pedidos-ilustracao temas/<id>.json --pular-pasta ilustracoes_chatgpt/<id> --lote 6`
   e informe ao usuário só o que ainda falta.
8. **Salvar:** commit das imagens originais, das versões limpas (`temas/imagens/`), da capa
   e do tema ilustrado na branch `livros/<id>`, e push.
9. **Entregar:** envie ao usuário a prévia da capa (`saida/<id>_ilustrado/so_frente/capa_frente.png`),
   o parecer do QA e o que falta.

## Critérios de qualidade
- [ ] Cada imagem salva com o nome do pedido certo (confira visualmente).
- [ ] Nenhuma imagem com texto, cinza ou sombreado usada.
- [ ] Diferenças conferidas pela contagem automática.
- [ ] As duas edições construídas sem ❌.
- [ ] Parecer do `livro-qa` anexado à resposta.

## Casos de teste
- 6 imagens do lote 1 → as 6 salvas com o nome certo, importadas, livro gerado com
  24 ilustrações ainda pendentes, mensagem listando os lotes restantes.
- Cena B de diferenças com 5 mudanças → importação acusa "REFAZER"; pedir novo passo 2.
