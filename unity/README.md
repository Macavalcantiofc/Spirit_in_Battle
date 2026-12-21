# Spirit in Battle — Projeto Unity (Fase 0)

Esqueleto do projeto, pronto para abrir no Unity Hub. Este é o passo de
validação do **build vazio** da Fase 0: abrir, trocar a plataforma para
Android, gerar o APK e instalar no celular de teste.

## O que tem aqui

- `Assets/Scenes/Bootstrap.unity` — cena mínima: câmera, luz direcional,
  um cubo e o objeto `Bootstrap` (só registra no log que o build abriu).
- `Assets/Scripts/Domain/CreatureData.cs` — ScriptableObject com os dados
  da criatura (id, nome, afinidade, atributos, ataques).
- `Assets/ScriptableObjects/Creatures/` — os 5 dados do time MVP 0.1,
  gerados a partir dos JSONs aprovados no repositório.
- `Assets/Scripts/Presentation/Bootstrap.cs` — script da cena inicial.
- Pastas `Scripts/Application/`, `Scripts/Infrastructure/` e `Prefabs/`
  criadas conforme `docs/ARCHITECTURE.md`, vazias por enquanto.

## Passo a passo (no Windows)

1. **Instalar o Unity Hub** (unity.com/download) e entrar com a conta Unity.
2. No Hub: **Installs → Install Editor → Unity 6.3 LTS (6000.3.30f1)**,
   marcando o módulo **Android Build Support** (inclui SDK, NDK e OpenJDK).
   Licença: **Unity Personal** (grátis).
3. No celular (S25 Ultra): **Ajustes → Sobre o telefone → tocar 7 vezes
   em "Número da versão"** → **Opções do desenvolvedor → Depuração USB**.
4. No Hub: **Projects → Add project from disk** → selecionar esta pasta
   `SpiritInBattle`. Se o Hub oferecer outra patch 6000.3.x, aceite a
   conversão — é só um ajuste de versão dentro da mesma LTS.
5. Com o projeto aberto: **File → Build Settings → Android → Switch
   Platform**. Depois **Build**, escolha uma pasta e aguarde o APK.
6. Instalar no S25 Ultra: conectar por USB e rodar
   `adb install caminho\do\apk` (o `adb` vem no Android SDK do Hub),
   ou copiar o APK para o celular e abrir o arquivo nele.
7. **Sucesso =** o app abre mostrando a tela azul-escura com um cubo e,
   no log, a linha `[Spirit in Battle] Bootstrap OK`.

## Observações honestas

- O projeto foi montado à mão, sem rodar a Unity aqui: a primeira abertura
  no seu computador é a validação real. Se o Hub reclamar de algo, me
  avisa com a mensagem exata que eu corrijo o arquivo.
- O pipeline ainda é o Built-in (padrão do template 3D). O **URP** do
  ADR-002 entra antes do trabalho da Fase 1: no Package Manager, instalar
  **Universal RP**, criar o asset (Create → Rendering → URP Asset) e
  apontá-lo em Edit → Project Settings → Graphics.
- O cubo pode aparecer magenta se a referência ao material padrão não
  resolver na primeira abertura: é só visual, não impede o teste.
- O Lagarto do Deserto está com nome e stats de **placeholder** (ver o
  campo `notes` no asset dele) — nada disso está aprovado ainda.
