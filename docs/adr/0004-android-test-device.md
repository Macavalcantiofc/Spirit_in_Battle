# ADR-004: Dispositivo Android de teste

- **Status:** Proposto
- **Data:** 09/12/2026

## Contexto

O MVP precisa de um dispositivo Android de referência para validar
builds, desempenho, GPS e câmera. O desenvolvedor usa um Samsung
Galaxy S25 Ultra como celular principal.

## Decisão

Usar o **Samsung Galaxy S25 Ultra** (Android 15, Snapdragon 8 Elite)
como dispositivo de referência do MVP, com depuração USB ativada.
Target API 35 (Android 15), conforme a exigência atual da Play Store;
API mínima seguindo o padrão da Unity 6.3.

## Consequências

- O S25 Ultra é um aparelho topo de linha: o desempenho medido nele é
  teto, não piso. Antes da Fase 4 (testes com jogadores), validar o
  jogo num aparelho intermediário para não aprovar um desempenho que só
  existe no S25 Ultra.
- O mesmo aparelho serve para testar o loop de descoberta no mundo real
  (GPS, câmera e scan) na área de teste do MVP.
