# Roadmap

## Fase 0: Fundação e pré-produção

- [x] Registrar visão, pilares, gameplay e arquitetura candidata.
- [x] Definir limites do MVP.
- [ ] Confirmar hardware de desenvolvimento e dispositivo Android de teste.
- [ ] Criar projeto Unity e validar build Android vazio.
- [ ] Validar build XR mínimo no Meta Quest.
- [ ] Registrar decisões de versão e pacotes em ADR.

**Saída:** ambiente de desenvolvimento reproduzível e build mínimo em pelo menos uma plataforma.

## Fase 1: Vertical slice sem geolocalização

- [ ] Criar cena de arena.
- [ ] Implementar controle de personagem/criatura.
- [ ] Implementar vida, dano, ataque e habilidade.
- [ ] Criar oponente simples.
- [ ] Implementar seleção e transformação em uma das cinco criaturas.
- [ ] Testar a batalha do início ao fim.

**Saída:** combate local jogável e compreensível.

## Fase 2: Descoberta e coleção mobile

- [ ] Exibir mapa e posição do jogador.
- [ ] Configurar três pontos de descoberta.
- [ ] Implementar distância e elegibilidade do encontro.
- [ ] Exibir criatura encontrada.
- [ ] Implementar scan simulado.
- [ ] Persistir criatura na coleção.
- [ ] Implementar tela de coleção e seleção.

**Saída:** jogador consegue descobrir, escanear e colecionar criaturas em uma área de teste.

## Fase 3: Experiência imersiva

- [ ] Validar passthrough e limites físicos no Quest.
- [ ] Exibir criatura em escala espacial.
- [ ] Implementar interação básica com controles do headset.
- [ ] Adaptar arena para MR/VR estacionária.
- [ ] Testar conforto, legibilidade e segurança.

**Saída:** demonstração imersiva curta, sem exigir recursos de mundo persistente.

## Fase 4: Integração e avaliação

- [ ] Definir identidade e formato de dados compartilhados.
- [ ] Avaliar sincronização mobile/Quest.
- [ ] Executar testes com jogadores.
- [ ] Medir conclusão do loop e pontos de abandono.
- [ ] Priorizar melhorias com base em evidências.

**Saída:** decisão fundamentada sobre continuar, ajustar ou reduzir escopo.

## Depois do MVP

Somente após validação:
- Backend e sincronização.
- Spawn dinâmico e eventos.
- Progressão e evolução.
- PvP online e matchmaking.
- Ranking e social.
- Ferramentas de criação de conteúdo.
- IA para NPCs ou experiências emergentes, se trouxer valor mensurável.

## Critério de conclusão do MVP

Uma pessoa que nunca viu o jogo deve conseguir, sem explicação externa:
1. Encontrar um ponto de descoberta no mapa.
2. Completar o scan de uma criatura.
3. Ver a criatura na coleção.
4. Selecioná-la e entrar em uma batalha.
5. Entender ataque, habilidade, dano e resultado da luta.
