# Roadmap

## Cronograma (aprovado em 09/12/2026)

Premissas: desenvolvimento solo, em meio período, a partir de 09/12/2026.
As datas são estimativas e podem ser ajustadas conforme o ritmo real.

| Fase | Período | Entrega |
|---|---|---|
| Fase 0 — Concluir a fundação | 09/12 a 22/12/2026 | Projeto Unity criado, build vazio validado no Android, decisões registradas em ADR (validação no Quest adiada para a Fase 3 — ver ADR-003) |
| Pausa de fim de ano | 23/12/2026 a 04/01/2027 | — |
| Fase 1 — Vertical slice | 05/01 a 06/02/2027 | Primeira batalha jogável de ponta a ponta |
| Fase 2 — Descoberta e coleção mobile | 09/02 a 06/03/2027 | Primeiro teste de scan no mundo real |
| Fase 3 — Experiência imersiva no Quest | 09/03 a 27/03/2027 | Demonstração imersiva curta |
| Fase 4 — Integração e avaliação | 30/03 a 17/04/2027 | MVP validado em 17/04/2027 |

Em paralelo, os modelos 3D das criaturas do MVP seguem no mesmo período:
Veltrix em janeiro, Nymara em fevereiro, Lodara e o Lagarto do Deserto em
março, para entrarem nas Fases 1 e 2 conforme ficarem prontos.


## Fase 0: Fundação e pré-produção

- [x] Registrar visão, pilares, gameplay e arquitetura candidata.
- [x] Definir limites do MVP.
- [x] Confirmar hardware de desenvolvimento e dispositivo Android de teste.
- [ ] Criar projeto Unity e validar build Android vazio.
- [ ] Validar build XR mínimo no Meta Quest — adiado para a Fase 3 (ADR-003): sem headset no momento.
- [x] Registrar decisões de versão e pacotes em ADR.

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
