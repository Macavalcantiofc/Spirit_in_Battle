# Arquitetura Técnica Inicial

## Objetivo arquitetural

Entregar um vertical slice jogável com baixo custo operacional e poucas dependências. A arquitetura deve permitir evoluir de protótipo local para experiência conectada sem construir antecipadamente uma plataforma MMO.

## Stack candidata

| Camada | Candidato inicial | Observações |
|---|---|---|
| Engine | Unity | Ecossistema maduro para mobile e XR |
| Linguagem | C# | Gameplay, domínio e integração |
| Mobile | Unity Android | Mapa, localização, scan e coleção |
| XR | Meta XR SDK / OpenXR conforme compatibilidade | Validar passthrough e interação no hardware alvo |
| Dados MVP | ScriptableObjects + JSON/local storage | Conteúdo configurável e coleção local |
| Backend futuro | API simples + banco gerenciado | Introduzir quando sincronização ou validação remota forem necessárias |
| Telemetria futura | Eventos mínimos e ferramenta compatível | Não bloquear o protótipo |

As versões específicas de Unity e SDKs devem ser escolhidas no início da implementação, conferindo compatibilidade oficial entre engine, Android e Quest. Evitar fixar versões neste documento antes de validar o ambiente de desenvolvimento.

## Visão lógica

```text
[Mobile Client]             [Quest Client]
      |                           |
      +-------- [Game Domain] -----+
                    |
          [Content / Creature Data]
                    |
          [Local Persistence MVP]

Futuro:
[Clients] -> [Game API] -> [Player / Collection / Encounter]
                         -> [World Spawn Configuration]
                         -> [Match / Combat Services]
```

O domínio do jogo deve evitar dependência direta de APIs específicas de plataforma. Localização, câmera, XR input e persistência devem ser acessados por adaptadores.

## Organização sugerida no Unity

- `Scenes/`: bootstrap, map/exploration, encounter e arena.
- `Scripts/Domain/`: Creature, PlayerCollection, Encounter e Combat.
- `Scripts/Application/`: casos de uso e orquestração.
- `Scripts/Infrastructure/`: persistência, localização e integrações.
- `Scripts/Presentation/`: UI, animações e feedback.
- `ScriptableObjects/`: definições de criaturas, habilidades e pontos de spawn.
- `Prefabs/`: criaturas, efeitos e elementos de interface.

A estrutura final deve acompanhar a escala real do projeto, sem criar camadas vazias por antecipação.

## Decisões e limites do MVP

1. **Sem backend obrigatório:** usar dados locais e configuração de conteúdo.
2. **Spawn controlado:** pontos e criaturas configurados para testes.
3. **Coleção local:** persistir descobertas no dispositivo.
4. **Combate local:** adversário controlado pelo jogo.
5. **Abstração de plataforma:** manter regras de jogo independentes de Android/Quest.
6. **Sem IA em runtime:** usar lógica determinística para oponente e sistemas do MVP.

## Evolução para online

Quando houver evidência de que o loop é divertido, avaliar:
- Autenticação e identidade de jogador.
- Sincronização e recuperação de coleção.
- Serviço de spawn e validação de encontros.
- Inventário e progressão no servidor.
- PvP online, matchmaking e autoridade de combate.
- Proteção contra spoofing de localização e captura fraudulenta.

Não confiar no cliente para decisões competitivas ou recompensas de valor quando houver economia online. A autoridade do servidor será importante nessa fase.

## Riscos técnicos

- Compatibilidade entre versões de Unity, Android e SDKs XR.
- Qualidade e precisão da localização em ambientes urbanos.
- Consumo de bateria e permissões de câmera/localização.
- Segurança física e acessibilidade dos pontos de encontro.
- Conforto e limites de movimento em MR/VR.
- Sincronização futura entre plataformas.

## ADRs

Decisões com impacto duradouro devem ser registradas em `docs/adr/` com contexto, opções, decisão e consequências. Não criar uma decisão irreversível sem protótipo quando a incerteza puder ser testada.
