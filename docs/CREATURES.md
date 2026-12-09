# Criaturas do MVP 0.1 — Spirit in Battle

Time de 5 criaturas originais para o MVP 0.1. Todas seguem o modelo de
criatura do `GAME_DESIGN.md` (`id`, `name`, `description`, `affinity`,
`health`, `power`, `defense`, `mobility`, `basic_attack`, `special_ability`,
`visual_asset`).

## Princípio ambientalista

Cada criatura vive num habitat que combina com seu elemento, seus poderes e
suas habilidades — o lugar explica o jeito de lutar. Os 5 habitats são
lugares reais e bem diferentes entre si: serra, falésia, rio, mata de
mangue e deserto.

## O time

| # | Criatura | Arquétipo | Afinidade | Habitat | Vida | Poder | Defesa | Mobilidade |
|---|----------|-----------|-----------|---------|-----:|------:|-------:|-----------:|
| 1 | Terralith | Guardião | Terra | Montanhas e formações rochosas | 120 | 55 | 95 | 30 |
| 2 | Veltrix | Ágil | Vento | Falésias e cristas de serra ventosas | 75 | 70 | 45 | 95 |
| 3 | Nymara | Canalizadora | Água | Rios e cachoeiras | 85 | 65 | 55 | 70 |
| 4 | Lodara | Tática | Veneno | Manguezais e pântanos | 90 | 60 | 60 | 55 |
| 5 | Lagarto do Deserto | Trapaceiro | Areia | Dunas e chapadas áridas | 80 | 65 | 50 | 85 |

- **Terralith** (`guardian-01`): guardião de pedra antiga. Básico: Soco de
  Rocha. Especial: Muralha Sísmica. Modelo 3D aprovado: `terralith-v8.glb`
  (pedra realista com textura PBR), integrado ao visualizador Terralith 3D.
- **Veltrix** (`agile-01`): ave de rapina blindada do vento. Básico: Lâmina
  de Vento. Especial: Rajada Fantasma.
- **Nymara** (`channeler-01`): guerreira das águas. Básico: Chicote de
  Correnteza. Especial: Redemoinho.
- **Lodara** (`tactician-01`): assassina do pântano. Básico: Lodo Ácido.
  Especial: Armadilha de Lodo.
- **Lagarto do Deserto** (`trickster-01`): pequeno guerreiro-lagarto que
  vence por truque e camuflagem. Básico: Finta de Areia. Especial: Miragem
  do Deserto. Nome definitivo ainda não escolhido; "Dunaris" foi sugerido
  como nome de trabalho.

Os valores de atributos são placeholders para testes, não números
definitivos de balanceamento (ver `GAME_DESIGN.md`).

## Direção de arte

- Estilo sofisticado inspirado em monstros do desenho Chaotic: guerreiros
  blindados, armadura em camadas, núcleo elemental brilhando no peito,
  arma de batalha, traço detalhado. As criaturas são originais — não são
  cópias de personagens do Chaotic nem de nenhuma outra obra.
- Artes conceito aprovadas (v2) em 09/12/2026: Veltrix, Nymara, Lodara e
  Lagarto do Deserto. Arte conceito do Terralith: `terralith-concept.png`.

## Estrutura de arquivos

```
assets/creatures/
  guardian-01/    Terralith — terralith.json, terralith-v8.glb,
                  terralith-concept.png, scripts de construção v8
  agile-01/       Veltrix — veltrix.json, veltrix-concept-v2.webp
  channeler-01/   Nymara — nymara.json, nymara-concept-v2.webp
  tactician-01/   Lodara — lodara.json, lodara-concept-v2.webp
  trickster-01/   Lagarto do Deserto — lagarto-deserto.json,
                  lagarto-deserto-concept-v2.webp
```

## Arquivos binários

As artes conceito (`.webp` / `.png`) e o modelo `terralith-v8.glb` são
arquivos binários e ainda não estão nesta branch: a integração atual do
GitHub só envia arquivos de texto. Eles devem ser adicionados a estas
pastas pela interface web do GitHub (arrastar e soltar) ou por `git` local.
Os arquivos `.json` desta branch já referenciam esses nomes de arquivo.
