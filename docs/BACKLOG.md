# Backlog do MVP 0.1

Backlog inicial para transformar a visão em entregas pequenas. Prioridade: **P0** bloqueia o vertical slice, **P1** melhora a experiência ou reduz risco, **P2** fica para depois da validação.

## Epic 1: Setup e build

- [ ] **P0** Criar projeto Unity com versão LTS compatível com os SDKs escolhidos.
- [ ] **P0** Configurar controle de versão e padrão de pastas.
- [ ] **P0** Gerar build Android de teste.
- [ ] **P1** Gerar build mínimo para Meta Quest.
- [ ] **P1** Documentar versões, requisitos e processo de build.

## Epic 2: Domínio de criaturas

- [ ] **P0** Definir modelo de dados Creature.
- [ ] **P0** Criar cinco definições de criatura via dados configuráveis.
- [ ] **P0** Definir atributos e habilidades básicas.
- [ ] **P1** Criar catálogo visual da coleção.
- [ ] **P1** Criar testes para regras básicas de atributos.

## Epic 3: Combate local

- [ ] **P0** Criar arena e câmera.
- [ ] **P0** Implementar movimento.
- [ ] **P0** Implementar ataque básico e aplicação de dano.
- [ ] **P0** Implementar vida e condição de fim.
- [ ] **P0** Implementar habilidade especial e recarga.
- [ ] **P0** Implementar oponente com comportamento determinístico.
- [ ] **P1** Implementar defesa ou esquiva.
- [ ] **P1** Adicionar feedback visual/sonoro.
- [ ] **P1** Testar legibilidade e resposta dos controles.

## Epic 4: Exploração mobile

- [ ] **P0** Solicitar permissão de localização com explicação clara.
- [ ] **P0** Exibir mapa e localização do jogador.
- [ ] **P0** Criar três pontos de descoberta configuráveis.
- [ ] **P0** Calcular proximidade e elegibilidade do encontro.
- [ ] **P1** Tratar GPS indisponível ou impreciso.
- [ ] **P1** Exibir instruções para interação em local seguro.
- [ ] **P1** Impedir interação durante deslocamento incompatível com segurança.

## Epic 5: Scan e coleção

- [ ] **P0** Criar fluxo de encontro.
- [ ] **P0** Implementar scan simulado com progresso e feedback.
- [ ] **P0** Registrar criatura descoberta.
- [ ] **P0** Persistir coleção localmente.
- [ ] **P0** Exibir coleção e detalhes.
- [ ] **P0** Permitir selecionar criatura para batalha.
- [ ] **P1** Tratar scan repetido e criatura já descoberta.

## Epic 6: Protótipo Meta Quest

- [ ] **P1** Validar passthrough e configuração de MR.
- [ ] **P1** Exibir modelo de criatura em escala espacial.
- [ ] **P1** Mapear controles para ações de combate.
- [ ] **P1** Criar arena estacionária.
- [ ] **P1** Validar limites físicos, conforto e acessibilidade.
- [ ] **P2** Avaliar interação com mãos.

## Epic 7: Qualidade e validação

- [ ] **P0** Criar roteiro de teste do loop completo.
- [ ] **P0** Testar em dispositivo real, não apenas no editor.
- [ ] **P1** Registrar falhas e métricas básicas de conclusão.
- [ ] **P1** Realizar teste com pessoas que não conhecem o projeto.
- [ ] **P1** Revisar riscos de privacidade, localização e segurança.
- [ ] **P2** Avaliar sincronização entre dispositivos.

## Definition of Done inicial

Uma tarefa está concluída quando:
- O comportamento funciona no ambiente alvo definido.
- O fluxo principal não depende de intervenção manual não documentada.
- Erros e estados vazios relevantes são tratados.
- A mudança foi testada e não quebrou o fluxo anterior.
- A documentação foi atualizada quando a decisão ou operação mudou.

## Próxima sequência recomendada

1. Setup Unity e build Android.
2. Modelo de dados das criaturas.
3. Arena e combate local.
4. Seleção/transformação.
5. Mapa e pontos de descoberta.
6. Scan e coleção persistida.
7. Protótipo Meta Quest.
