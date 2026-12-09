# Terralith v8 — versão REALISTA para comparar com a v7 facetada

**Data:** 2026-12-09 · **Status:** modelo construído e renderizado localmente;
NÃO integrado ao artefato Terralith 3D, NÃO publicado, NÃO enviado ao GitHub.
A escolha v7 (facetada) vs v8 (realista) é do usuário, com base nos renders.

## Arquivos

| Arquivo | Descrição | Tamanho |
|---|---|---|
| [terralith-v8.glb](sandbox://workspace/spirit-monster/terralith-v8.glb) | Modelo novo (não sobrescreve v6/v7) | 974.672 bytes (~952 KB) |
| [build_model_v8.py](sandbox://workspace/spirit-monster/build_model_v8.py) | Script de construção (trimesh, reproduzível) | 24 KB |
| [textures_v8.py](sandbox://workspace/spirit-monster/textures_v8.py) | Gerador das texturas PBR procedurais | 7 KB |
| [textures/stone-1024.jpg](sandbox://workspace/spirit-monster/textures/stone-1024.jpg) | Albedo da pedra 1024px | 177 KB |
| [textures/stone-normal.jpg](sandbox://workspace/spirit-monster/textures/stone-normal.jpg) | Normal map da pedra 512px (de height map) | 22 KB |
| [textures/stone-rough.jpg](sandbox://workspace/spirit-monster/textures/stone-rough.jpg) | Roughness da pedra 512px | 18 KB |
| [textures/armor-512.jpg](sandbox://workspace/spirit-monster/textures/armor-512.jpg) | Albedo da armadura 512px | 55 KB |
| [textures/armor-rough.jpg](sandbox://workspace/spirit-monster/textures/armor-rough.jpg) | Roughness da armadura 512px | 52 KB |
| [render_v8.py](sandbox://workspace/spirit-monster/render_v8.py) | Rasterizador PBR offline (numba, per-pixel) | 17 KB |
| [renders-v8/front.png](sandbox://workspace/spirit-monster/renders-v8/front.png) | Render frontal | — |
| [renders-v8/back.png](sandbox://workspace/spirit-monster/renders-v8/back.png) | Render de costas | — |
| [renders-v8/three-quarter.png](sandbox://workspace/spirit-monster/renders-v8/three-quarter.png) | Render 3/4 | — |
| [renders-v8/closeup-chest-head.png](sandbox://workspace/spirit-monster/renders-v8/closeup-chest-head.png) | Close-up peito/cabeça | — |
| [renders-v8/closeup-face.png](sandbox://workspace/spirit-monster/renders-v8/closeup-face.png) | Close-up do rosto | — |
| [renders-v8/closeup-crystal.png](sandbox://workspace/spirit-monster/renders-v8/closeup-crystal.png) | Close-up do cristal | — |

Ambiente: venv em `~/workspace/spirit-monster/.venv-v6` (trimesh 5.2.2, numpy,
Pillow, numba 0.68.1, scipy). Sem GPU; 1,5 CPU compartilhada, 6 GB RAM.

## O que mudou vs v7

### Geometria — pedra realista, não prismada
- Peças de pedra subdivididas (icosfera subdiv 2, 320 faces) e deslocadas
  com ruído suave multi-escala (senos de baixa/média frequência, contínuo),
  com **normais suaves** — nada de sombreamento plano, nenhum plano
  prismático visível no corpo de pedra. A pedra lê como rocha desgastada:
  formas arredondadas, saliências suaves, bordas erodidas, mesma silhueta
  (corpo largo, pernas curtas, punhos enormes, cabeça baixa entre ombros).
- Cristal mantido como gema lapidada facetada (gemas reais são facetadas);
  armadura mantida como placas rachadas, suavizadas; sobrancelha e placa do
  topo da cabeça voltaram a ser facetadas (v8.1: o sombreamento suave as
  tinha transformado em "salsichas" lisas).
- 89 nós, 81 geometrias, 13.172 faces, 16.800 vértices. Bounds:
  x −0,96…0,95 · y 0,00…2,47 · z −0,43…0,50. Pés em y=0, frente para +Z.

### Texturas PBR de verdade (1024px pedra)
- Albedo 1024px: estratos sedimentares, rachaduras ramificadas, veios
  minerais, grão fino, manchas de líquen, variação quente/fria.
- Normal map gerado de um height map (Sobel) e roughness map (pedra ~0,88,
  com variação; cristal mais liso). Armadura 512px com rachaduras.
- Materiais no GLB usam `baseColorTexture` + `normalTexture` +
  `metallicRoughnessTexture` (50/46/50 de 81 geometrias; o resto usa cor por
  vértice). Tamanho final 974.672 bytes — abaixo da meta de 1,5 MB, leve
  para celular (normal/roughness em 512px economizaram ~580 KB vs a v8.1).

### Musgo
- Tufos de folhas da v7 + montes de musgo 3D (esferas achatadas com
  relevo, 3 por tufo, 4 tons de verde) nos ombros, pescoço, antebraços e pés.

### Mantido da v7
Rosto (sorriso curvo largo, sobrancelha em dois blocos, olhos âmbar em
órbitas escuras — levemente menores na v8), cristal hexagonal grande e
saliente só na frente do peito, ombreiras terracota, proporções e pivôs do
soco verificados no GLB recarregado: `shoulder_R` (0,60·1,60·0) →
`elbow_R` (0,60·1,12·0) → `fist_R` (0,60·0,68·0), espelhado no L, cabeça
em nó próprio (0·1,98·0).

## Como foi renderizado (e um bug encontrado no caminho)
`render_v8.py`: rasterizador per-pixel com numba (z-buffer, interpolação
com correção de perspectiva, normais suaves interpoladas, amostragem
bilinear do albedo, perturbação da normal pelo normal map via TBN,
roughness do mapa MR, luz chave quente + preenchimento frio + luz de
contorno + luz traseira + ambiente hemisférico, especular Blinn-Phong
guiado pela roughness, emissivo para olhos/cristal). Vistas com o mesmo
enquadramento da v7 para comparação direta. Renders **vistos de fato**
(3 iterações):
- v8.1: pedra estourada de branco (iluminação quente demais), olhos e
  cristal bege-claros e musgo cinza — causa encontrada: após o round-trip
  do GLB, o trimesh guarda as cores por vértice em
  `vertex_attributes['color']` de um `TextureVisuals`, e meu coletor caía
  num cinza padrão. Corrigido: ler `vertex_attributes['color']` e, na
  falta, o `baseColorFactor` do material.
- v8.2: cores certas (olhos âmbar, cristal âmbar, musgo verde), mas costas
  quase pretas (sem luz traseira) e musgo em discos chatos. Corrigido com
  luz traseira e montes de musgo mais arredondados.
- v8.3 (final): frente, costas, 3/4 e close-ups legíveis, pedra cinza
  médio com rachaduras/estratos visíveis.

## O que os renders mostram
- **Frente:** golem de rocha desgastada, câmera frontal, sorriso curvo
  escuro visível, olhos âmbar brilhantes, cristal hexagonal âmbar com
  centro mais claro, ombreiras terracota rachadas, musgo verde nos ombros/
  braços/pés, punhos e pés grandes. Nenhum plano prismático no corpo.
- **Rosto (close-up):** sobrancelha pesada facetada em dois blocos, olhos
  âmbar, sorriso em arco de contas (segmentação visível em close extremo).
- **Cristal (close-up):** hexágono âmbar com facetas e centro mais claro;
  ainda sem brilho interno/derrame de luz sobre a pedra (o renderizador
  offline não faz bloom; no Three.js o emissivo deve brilhar mais).
- **3/4:** o cristal se projeta como gema 3D; braços/pernas/ombreiras
  mantêm a leitura de golem.
- **Costas:** pedra cinza com rachaduras, placas dorsais, ombreiras e
  musgo, **sem cristal** (correto).

## Comparação honesta: v8 vs v7 vs arte conceito
A arte conceito em si é pedra cortada estilizada — blocos grandes com
fendas escuras contínuas entre eles. A v8 abandona isso de propósito.

| Aspecto | v7 (facetada) | v8 (realista) | Comentário |
|---|---|---|---|
| Silhueta / proporções | ~88% | ~88% | Idênticas — mesma base |
| Rosto (sorriso, sobrancelha, olhos) | ~88% | ~88% | Mesmo rosto; olhos um pouco menores na v8 |
| Cristal / olhos / ombreiras | ~90% | ~88% | Âmbar correto nos dois; na v8 o cristal é menos "gema brilhante" neste renderizador |
| Pedra como **rocha real** | ~60% | ~88% | v8: rocha desgastada, sem planos; v7: prismas |
| Pedra como **o desenho** | ~85% | ~70% | O desenho é blocos com fendas; a v8 funde os blocos numa massa contínua |
| Detalhe de superfície | ~78% | ~85% | v8: textura 1024 + normal/roughness visíveis; rachaduras e líquen legíveis |
| Musgo | ~78% | ~75% | v8: montes verdes arredondados, melhores que discos, mas ainda leem como "boinas" lisas, não mofo felpudo |
| Costas | ~82% | ~85% | v8: legível, com textura; placas dorsais leem como dois discos lisos |
| **Total vs conceito** | **~88–89%** | **~85–87%** | Empate técnico em direções opostas |

**Veredito:** se o objetivo é "mais perto do desenho", a v7 ganha (o
desenho já é facetado). Se o objetivo é "mais parecido com rocha de
verdade", a v8 ganha com folga. Nenhuma das duas bate 90% contra o
conceito — a v7 perde no detalhe/fendas, a v8 perde na segmentação em
blocos do desenho.

## O que falta antes de ir para o visualizador
1. Escolha do usuário: v7 facetada ou v8 realista (ou um híbrido: pedra
   v8 com fendas escuras entre blocos, como no desenho — possível, mas é
   outra iteração).
2. Integração ao artefato Terralith 3D com o .glb escolhido, câmera
   inicial frontal, e remontar Soco de Rocha e Muralha Sísmica usando os
   nós `shoulder_R` / `elbow_R` / `fist_R`.
3. No visualizador (Three.js `MeshStandardMaterial`), os mapas normal e
   roughness da v8 funcionam nativamente; o emissivo do cristal/olhos deve
   brilhar mais que neste renderizador offline.
4. Não commitar no GitHub sem aprovação explícita do usuário.
