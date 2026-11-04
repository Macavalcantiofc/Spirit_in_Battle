# Spirit in Battle

**Spirit in Battle** é um jogo de exploração geolocalizada, captura de criaturas e combate competitivo. Criaturas habitam pontos do mundo real; o jogador explora esses lugares, encontra e escaneia criaturas, adiciona-as à coleção e pode assumir sua forma para lutar usando habilidades próprias.

A experiência combina exploração no celular com sessões imersivas em realidade mista/virtual em dispositivos compatíveis, como Meta Quest.

> **Status:** pré-produção / definição do MVP  
> **Objetivo imediato:** validar um ciclo de jogo pequeno, divertido e tecnicamente viável antes de expandir mundo, conteúdo ou infraestrutura.

## Visão rápida

1. **Explore:** descubra locais e pontos de interesse no mapa.
2. **Encontre:** aproxime-se de um ponto de spawn e descubra uma criatura.
3. **Escaneie:** conclua uma interação de scan para registrá-la.
4. **Colecione:** consulte criaturas, atributos e habilidades.
5. **Transforme-se:** assuma a forma de uma criatura selecionada.
6. **Lute:** enfrente outra criatura em uma arena de combate.

## Plataformas

- **Mobile (primeiro alvo):** mapa, localização, descoberta, scan, coleção e progressão.
- **Meta Quest (alvo imersivo):** realidade mista/virtual para visualizar criaturas e experimentar combate.
- A experiência deve continuar fazendo sentido sem headset. O Quest amplia o jogo, não deve ser uma dependência para o loop principal.

## MVP 0.1

O primeiro vertical slice deve provar o ciclo completo em pequena escala:

- Uma área de teste controlada.
- Três pontos de descoberta.
- Cinco criaturas originais.
- Spawn determinístico/configurável.
- Interação de scan simulada ou baseada em câmera, conforme viabilidade do protótipo.
- Coleção local persistida.
- Seleção e transformação em uma criatura.
- Combate local contra um oponente controlado pelo jogo, com movimentação, ataque, defesa e vida.

**Fora do MVP:** MMO, mundo persistente global, economia complexa, PvP online com matchmaking, geração procedural em escala, IA generativa em runtime e backend distribuído.

## Documentação

- [Visão do produto](docs/VISION.md)
- [Gameplay e loop principal](docs/GAMEPLAY.md)
- [Game design inicial](docs/GAME_DESIGN.md)
- [Arquitetura técnica](docs/ARCHITECTURE.md)
- [Roadmap](docs/ROADMAP.md)
- [Backlog do MVP](docs/BACKLOG.md)

## Princípios de desenvolvimento

- Validar diversão e usabilidade antes de escalar tecnologia.
- Manter o jogo independente de fornecedor sempre que possível.
- Priorizar Unity + C# para o cliente de jogo e avaliar os SDKs oficiais de cada plataforma.
- Tratar localização e segurança física como requisitos de produto, não como detalhes de implementação.
- Construir sistemas pequenos, observáveis e substituíveis.
- Usar IA como acelerador de desenvolvimento e, futuramente, como recurso de jogo somente quando houver valor claro.

## Como contribuir com decisões

Decisões relevantes devem ser registradas em documentos ou ADRs (Architecture Decision Records). Toda escolha de tecnologia deve considerar custo, experiência do jogador, capacidade da equipe e risco de integração.

Consulte [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) antes de introduzir serviços ou dependências novas.
