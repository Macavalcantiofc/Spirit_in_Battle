# Gameplay e Loop Principal

## Loop principal

`Explorar → Encontrar → Escanear → Colecionar → Escolher → Transformar → Lutar → Evoluir`

O MVP implementa os seis primeiros passos e uma batalha local simples. Evolução e progressão persistente ficam como hipóteses para etapas posteriores.

## 1. Exploração geográfica

- O mapa apresenta a posição do jogador e pontos de descoberta.
- Cada ponto pode ter uma ou mais criaturas associadas.
- Para o MVP, usar uma área de teste pequena e coordenadas configuradas manualmente.
- O jogo deve comunicar distância e condições de interação sem exigir atenção visual contínua durante o deslocamento.

**Regra de segurança:** interações de scan, combate e menus devem ser bloqueadas ou adiadas quando o jogador estiver em movimento acima de um limite configurado. Nunca incentivar acesso a propriedades privadas, áreas restritas ou locais perigosos.

## 2. Spawn e encontro

Um ponto de interesse elegível pode disponibilizar uma criatura. No protótipo, o spawn deve ser determinístico para facilitar testes: ponto A apresenta criatura X, ponto B apresenta criatura Y, e assim por diante.

Mais tarde, o sistema poderá considerar bioma, horário, evento, raridade e capacidade do local. Essas regras não são necessárias para validar o MVP.

## 3. Scan e captura

Fluxo mínimo:
1. Jogador chega a uma distância segura configurada.
2. O jogo apresenta a criatura e instruções de interação.
3. Jogador inicia o scan.
4. Uma sequência curta de progresso/feedback confirma a leitura.
5. A criatura é registrada na coleção.

O MVP pode simular o scan com uma interface de câmera e feedback visual. Reconhecimento visual real não é requisito inicial.

## 4. Coleção

Cada criatura deve apresentar:
- Identificador único.
- Nome e descrição curta.
- Elemento ou afinidade.
- Atributos básicos.
- Habilidades disponíveis.
- Estado de descoberta.

A coleção inicial pode ser salva localmente. Sincronização em nuvem fica para depois da validação.

## 5. Transformação

O jogador seleciona uma criatura disponível e assume seu avatar no modo de batalha. A transformação deve refletir:
- Modelo e animações.
- Movimento.
- Ataque básico.
- Habilidades especiais.
- Atributos de combate.

No MVP, a transformação acontece dentro de uma cena de combate, sem exigir transformação em tempo real no mapa.

## 6. Combate

Combate inicial em arena local:
- Um jogador controla sua criatura.
- Um oponente controlado pelo jogo serve como adversário.
- Barra de vida e feedback de dano.
- Movimento, ataque básico, defesa/esquiva simples e uma habilidade especial.
- Condição clara de vitória e derrota.

O combate deve priorizar legibilidade e resposta dos controles. Balanceamento competitivo avançado não faz parte do primeiro protótipo.

## 7. Plataformas e modos

**Mobile:** mapa, encontro, scan, coleção e preparação.

**Meta Quest:** visualização espacial de criaturas e protótipo de arena em MR/VR. Começar com uma experiência estacionária, com limites físicos claros e sem exigir locomoção artificial complexa.

A decisão de quais ações serão compartilhadas entre plataformas deve ser validada com testes de usabilidade.
