# ADR-001: Versão da Unity

- **Status:** Proposto
- **Data:** 09/12/2026

## Contexto

A Fase 0 exige criar o projeto Unity e validar um build Android vazio.
A versão da engine precisa ser estável, suportada por pelo menos todo o
cronograma do MVP (até 17/04/2027) e compatível com o Meta XR SDK / OpenXR
quando o Quest entrar no projeto.

## Opções consideradas

- **Unity 6.3 LTS (6000.3.x):** LTS atual, suporte até dezembro de 2027.
  Ecossistema Quest validado sobre ela. Recomendada por guias atuais.
- **Unity 6.7 LTS (6000.7.x):** LTS mais recente, lançada em 09/12/2026.
  Recém-lançada, com menos tempo de uso em produção.
- **Unity 6.6 (Update):** release de recursos, sem o período de suporte
  longo de uma LTS.

## Decisão

Usar **Unity 6.3 LTS (6000.3.x)**, instalada via Unity Hub no Windows,
com o módulo **Android Build Support** (SDK, NDK e OpenJDK gerenciados
pelo Hub). Licença **Unity Personal**.

## Consequências

- Versão fixa e reproduzível para todo o MVP; atualizações só de patch
  dentro da linha 6000.3.x.
- Compatível com o Meta XR SDK (que exige Unity 6000.0.66f2 ou superior)
  quando o hardware Quest estiver disponível.
- A decisão pode ser revisitada se a 6.7 LTS se mostrar estável e trouxer
  um ganho concreto para o projeto.
