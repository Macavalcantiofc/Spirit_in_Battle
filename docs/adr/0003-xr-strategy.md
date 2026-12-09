# ADR-003: Estratégia de XR e Quest

- **Status:** Proposto
- **Data:** 09/12/2026

## Contexto

O projeto prevê o Meta Quest como extensão imersiva opcional, mas o
desenvolvedor não possui um headset no momento. A Fase 0 pedia validar
um build XR mínimo no Quest, o que não é possível sem o hardware.

## Opções consideradas

- **Adiar a validação Quest para a Fase 3:** o jogo é mobile-first e
  faz sentido sem headset; o Quest não é exigido pelo loop principal.
- **Comprar um Quest agora:** custo imediato, sem necessidade para o
  vertical slice.
- **Emular/testar sem hardware:** não valida passthrough, conforto nem
  interação real; dá falsa confiança.

## Decisão

**Adiar a validação do build XR mínimo para a Fase 3** (experiência
imersiva), quando houver um headset disponível. A Fase 0 passa a cobrir
só o build Android vazio no celular. Quando o Quest entrar, o caminho
será **OpenXR com o perfil do Meta Quest** (o plugin Oculus XR está
descontinuado), com o **Meta XR SDK** por cima para passthrough e
rastreamento de mãos, e o **XR Interaction Toolkit 3.x**.

## Consequências

- O cronograma da Fase 0 perde o item de Quest; nada mais muda, porque
  o MVP não depende do headset.
- O projeto deve manter a abstração de plataforma (regras de jogo
  independentes de Android/Quest) para o Quest entrar depois sem
  reescrita.
- O `docs/ROADMAP.md` precisa refletir o adiamento.
