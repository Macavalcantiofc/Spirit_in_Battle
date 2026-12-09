# ADR-002: Render pipeline

- **Status:** Proposto
- **Data:** 09/12/2026

## Contexto

O jogo roda primeiro no celular (Android) e depois, como extensão
opcional, no Meta Quest. O pipeline precisa ser leve no mobile e
compatível com XR.

## Opções consideradas

- **URP (Universal Render Pipeline):** leve, padrão para mobile e XR,
  com bom desempenho em GPUs de celular.
- **Built-in Render Pipeline:** legado, sem evolução ativa; pior
  desempenho e compatibilidade com recursos novos de XR.
- **HDRP:** qualidade alta, mas pesado demais para celular e Quest.

## Decisão

Usar **URP**, criando o projeto a partir do template 3D (URP) da Unity.

## Consequências

- Desempenho adequado no S25 Ultra e em aparelhos mais fracos.
- Caminho direto para o Quest depois, sem trocar de pipeline.
- Alguns efeitos avançados de HDRP não estarão disponíveis; não são
  necessários para o MVP.
