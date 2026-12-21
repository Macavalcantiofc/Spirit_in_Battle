# Proposta: ataque especial ativado por voz

- **Status:** proposta registrada em 2026-12-21, aguardando validação em protótipo
- **Inspiração:** Mage Arena (Steam, 2025, desenvolvedor solo) — feitiços lançados falando no microfone viraram o jogo inteiro e um mini-hit.

## A ideia

No Spirit in Battle, o jogador se transforma na criatura para lutar. A proposta: o **ataque especial é ativado pela voz** — o jogador fala (ou grita) o nome do especial e a criatura executa. Exemplos:

- Terralith: gritar **"Muralha Sísmica!"** levanta a parede de pedra.
- Veltrix: **"Rajada Fantasma!"**
- Nymara: **"Redemoinho!"**
- Lodara: **"Armadilha de Lodo!"**

## Por que combina com o Spirit

- **Fantasia:** você *é* a criatura; rugir o nome do ataque é parte de ser o monstro, não um botão a mais.
- **Segurança:** o design já pede nunca exigir olhar pra tela andando/dirigindo — falar não exige olhar.
- **Diferenciação:** combate de criaturas por voz é território pouco explorado; vira a assinatura do jogo e conteúdo gravável/compartilhável.
- **Acessibilidade:** alternativa a comandos complexos de toque, especialmente no modo imersivo (Quest), onde falar é natural.

## Cuidados de design

- Reconhecimento de voz em PT-BR precisa tolerar sotaque, ruído de rua e empolgação (grito ≠ fala calma). Testar cedo no S25 Ultra.
- Sempre existir **alternativa por toque** (nem todo lugar dá pra gritar; nem todo jogador pode/quere falar).
- Erro de reconhecimento não pode punir: feedback claro e chance de repetir sem perder o turno/recarga.
- Privacidade: processar no aparelho sempre que possível; deixar claro quando o microfone está ativo.

## Validação sugerida

Protótipo mínimo na Fase 1 (vertical slice): Terralith em arena, especial ativado por voz com 1 comando ("Muralha Sísmica"), medindo taxa de acerto do reconhecimento e reação de quem testa. Se a reação for "de novo!", a mecânica entra no design oficial; se frustrar, fica como modo opcional ou é descartada.

## Relação com outras ideias

A mesma mecânica está registrada como ideia de jogo mobile próprio e de arena no Roblox no repositório Forja-de-Ideias (ideias 17 e 18). Testar num projeto alimenta o outro.
