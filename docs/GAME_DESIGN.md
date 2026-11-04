# Game Design Inicial

## Escopo de conteúdo do MVP

| Conteúdo | Quantidade | Objetivo |
|---|---:|---|
| Área de teste | 1 | Validar exploração |
| Pontos de descoberta | 3 | Validar spawn geográfico |
| Criaturas | 5 | Testar variedade |
| Arena | 1 | Validar combate |
| Habilidades por criatura | 1 especial + ataque básico | Criar identidade mínima |
| Oponente de combate | 1 comportamento simples | Permitir batalha offline |

Todos os nomes, visuais, silhuetas, histórias e habilidades devem ser originais. As referências de gênero servem apenas para orientar a experiência, não para reproduzir personagens, marcas, criaturas, interface, termos ou elementos protegidos de outras obras.

## Modelo inicial de criatura

Cada criatura deve ter:
- `id`: identificador estável.
- `name`: nome original.
- `description`: fantasia e personalidade em uma frase.
- `affinity`: afinidade/elemento.
- `health`: vida.
- `power`: poder ofensivo.
- `defense`: defesa.
- `mobility`: mobilidade.
- `basic_attack`: ataque primário.
- `special_ability`: habilidade característica.
- `visual_asset`: referência do modelo e animações.

Os valores iniciais serão placeholders para testes, não números definitivos de balanceamento.

## Arquétipos sugeridos

Para garantir estilos diferentes sem inflar o escopo:
1. **Guardião:** resistente, lento, controle de espaço.
2. **Ágil:** rápido, baixa resistência, ataques curtos.
3. **Canalizador:** habilidade de alcance, mobilidade moderada.
4. **Brutamontes:** alto impacto, recuperação lenta.
5. **Tático:** armadilhas ou debuffs simples.

Os arquétipos são funções de design. Aparência, lore e nomes finais serão criados separadamente.

## Controles de combate do protótipo

- Movimento direcional.
- Ataque básico.
- Defesa ou esquiva.
- Habilidade especial.
- Pausa/retorno.

No Quest, mapear essas ações para controles confortáveis e manter a experiência dentro de uma área física segura. No mobile, não tentar reproduzir combate de ação complexo com controles pequenos antes de testar a ergonomia.

## Feedback obrigatório

- Confirmação visual e sonora de scan concluído.
- Feedback claro de dano recebido e causado.
- Indicação de recarga da habilidade.
- Estado de vitória/derrota.
- Explicação breve de cada habilidade.

## Fora do escopo inicial

- Árvore extensa de evolução.
- Equipamentos e crafting.
- Mercado ou troca entre jogadores.
- Clãs, guildas e temporadas.
- Ranking global.
- Economia virtual ou monetização.
- Geração de criaturas por IA.
