---
name: livro-orquestrador
description: Conduz um livro da Coleção Gizinho de ponta a ponta (planejar, imagens no ChatGPT, produzir, QA, aprovação, publicação) e retoma de onde parou. Use para "criar/continuar um livro".
---

# Orquestrar um livro da Coleção Gizinho

Projeto: `livros_colorir/`. Esta skill não faz o trabalho de cada etapa: descobre em que
etapa o livro está e chama a skill certa. As imagens são sempre geradas pelo usuário no
ChatGPT dele (sem API paga; automatizar o ChatGPT pelo navegador viola os termos da OpenAI).

## Descobrir a etapa (pelo que existe nos arquivos)

| Situação | Etapa | Ação |
|---|---|---|
| Não existe `temas/<id>.json` | Planejar | skill `livro-planejar` → **checkpoint 1** |
| Tema existe, faltam imagens (`pedidos-ilustracao --pular-pasta` ainda lista itens) | Imagens | enviar ao usuário só os prompts que faltam; aguardar as imagens |
| Usuário enviou imagens | Produzir | skill `livro-produzir` |
| Nada pendente e sem `saida/<id>_ilustrado/parecer.md` APROVADO | QA | skill `livro-qa` |
| Parecer APROVADO | **Checkpoint 2** | pedir aprovação final ao usuário com capa, prévia e parecer |
| Aprovado pelo usuário | Publicação | preparar os arquivos da edição certa para a gráfica e o roteiro de cadastro; **o usuário publica** |

## Checkpoints humanos (não pule)
1. **Tema:** o usuário aprova ou troca o tema planejado antes de gerar as imagens.
2. **Livro final:** o usuário aprova a capa e as páginas antes de publicar.
3. **Publicação:** feita pelo usuário na plataforma (UmLivro/Uiclap/KDP não têm publicação
   automática segura).

## Regras
- No máximo 3 pedidos de refazer por imagem; depois disso, proponha trocar o desenho.
- Sempre informe ao usuário o que foi feito, o que falta e quanto tempo dele isso exige.
- Trabalhe na branch `livros/<id>`; commit e push a cada etapa concluída.

## Casos de teste
- "continuar o Volume 1" → detecta que faltam lab_maca, lab_cachorro, lab_casa e
  dif_sapo_b e envia só esses 4 prompts.
- "novo livro: fazenda" → chama `livro-planejar` e para no checkpoint 1 com o plano.
