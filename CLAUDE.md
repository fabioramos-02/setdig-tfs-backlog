# setdig-tfs-backlog — instruções do projeto

Repositório de **relatório semanal** individual (work items do Fabio). Guarda o CSV exportado da query do TFS, o resumo
em prosa de cada semana, e publica uma página única no GitHub Pages.

**Este repo não escreve no TFS.** Quem lança demanda é `../lancar-demandas-xvia`. Aqui só entra
o que já aconteceu, na forma de CSV exportado. Não misture os dois fluxos.

## O que o repo tem

| Caminho | O que é |
|---|---|
| `dados/AAAA-MM-DD.csv` | export bruto da query do TFS. Nunca editar à mão. |
| `relatorios/AAAA-MM-DD.json` | visão executiva da semana (v2, desde 27/11/2026), com decisões, situação das pendências e RASTRO. |
| `relatorios/AAAA-MM-DD.md` | resumo em prosa das semanas antigas. A página usa quando não há `.json`. |
| `tests/test_build.py` | situação, compromissos e validação do JSON (`python -m pytest -q tests`). |
| `build.py` | junta os dois e reescreve `index.html`. |
| `index.html` | **gerado** entre `/*DATA_START*/` e `/*DATA_END*/`. O resto do arquivo é template — pode editar. |

A data no nome é sempre a **sexta-feira** que fecha o recorte. O período exibido vai da segunda
àquela sexta. CSV e md de uma mesma semana têm o mesmo nome.

## Depois de mexer em dados/ ou relatorios/

```bash
python build.py
```

Sem isso a página não muda. O `build.py` aborta se os marcadores sumirem do `index.html`.

## Regras do relatório

- **Sem `Description` na query.** É HTML, infla o CSV e nada na página usa.
- **Sem filtro de `State` na query.** O recorte por estado é feito aqui, no `build.py`. Query que
  filtra `Done` esconde o pendente e o bloqueado — que é o que a reunião de segunda precisa ver.
- **PBI, Feature e Epic não viram linha.** Eles dão o agrupamento. Contar PBI como pendência infla
  o número sem dizer nada. O que aparece são Tasks e Bugs.
- **Situação da pendência** (atrasada, aguardando decisão, aguardando terceiro, risco, em execução, priorizada,
  planejada): regra no `build.py` (`situacao()`), classificação da IA no JSON da semana. Pendência não é atraso. A
  tag `bloqueio` continua valendo como antes.
- **O prefixo `[SGD] - ` é removido na exibição.** Todo item do time tem; repetir em cada linha é
  ruído.

## A visão executiva

Campos do JSON, checklist de governança (não inventar, conclusão ≠ aprovação, pendência ≠ atraso), RASTRO e
congelamento depois do alinhamento: tudo na skill `/semana` (`~/.claude/skills/semana/SKILL.md`), que é a única fonte.
Semana congelada (`congelado_em`) não se regera; correção vai em `correcoes`.

**Números:** concluídas na semana e pendências acumuladas são contas separadas. O `build.py` grava
`stats.novos` (abertos criados na semana). A página não mostra % de concluídas sobre o total.

## A página

Visual do MS Design System: tokens `--ds-*` embutidos no `<style>` do `index.html`, sem CSS
externo. Quatro abas (teclado com setas): **Visão executiva** (KPIs, destaque, decisões, entregas × atenção,
prioridades, frentes, compromissos da semana anterior e o RASTRO), **Backlog** (composição, pendências por situação e
por frente, concluídas), **Histórico** (concluídas por semana em SVG) e **Decisões** (desta semana e da anterior).
Todo `#id` vira link do TFS. Para conferir: servidor `setdig-tfs-backlog` no `.claude/launch.json` do lancar-demandas-xvia.

Os dados são embutidos no HTML, sem `fetch`. Isso mantém a página abrindo por duplo clique
(`file://`) e no Pages sem CORS. Se for adicionar dado novo, siga o mesmo caminho.

## Publicação

GitHub Pages, *deploy from a branch*: raiz de `master`. `git push origin master` republica.
**Não criar `.github/workflows` de Pages** — conflita com o modo legacy configurado no servidor.

## O que este repo não faz

- Não consulta a API do TFS. O CSV vem do `../lancar-demandas-xvia` (`python -m src.semana`), que grava
  em `dados/` no formato do export da UI. O export manual pela UI continua valendo.
- Não edita work item, não muda estado, não comenta.
- Não guarda backlog paralelo. Isso era o propósito antigo e foi descontinuado em 04/09/2026.
