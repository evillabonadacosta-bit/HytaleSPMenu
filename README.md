# HytaleSPMenu — Menu single-player (comandos + criativo no survival)

Mod (plugin Java) para o Hytale **0.8.1 (release)**, feito para usar **no seu
próprio mundo local**. Ele não é cheat de servidor público e não afeta ninguém:
só carrega nos mundos em que **você** o ativa, e por padrão só obedece ao
**dono do mundo single-player**.

> No Hytale, o modo "survival" que você cria no launcher chama-se **Adventure**
> nas configs do jogo. É esse modo que este mod complementa.

## O que ele faz

No chat do jogo (tecla de chat), com o mod ativado no mundo:

| Comando | Efeito |
|---|---|
| `/spmenu` ou `/spmenu help` | Mostra o menu de comandos |
| `/spmenu creative` (ou `criativo`) | Entra no modo **criativo** (voa, blocos ilimitados) |
| `/spmenu adventure` (ou `survival`) | Volta para o modo **aventura/survival** |
| `/spmenu heal` | Restaura a vida |
| `/spmenu op` | Ativa o Admin local (`hytale:Admin`) e libera os comandos **nativos** do jogo: `/gamemode creative`, `/gamemode adventure`, `/tp`, `/give` etc. |
| `/spmenu desop` | Remove o Admin local (os comandos do `/spmenu` continuam valendo) |
| `/spmenu status` | Mostra modo atual, se você é o dono do single-player e se está Admin |

Ao entrar num mundo single-player com o mod ativo, você recebe a mensagem
`[SPMenu] Menu single-player ativo. Digite /spmenu...` e, pela config padrão,
o Admin local já vem ativado — ou seja, `/gamemode creative` nativo também
funciona direto.

## Segurança (single-player de verdade)

- O jar precisa estar em `UserData\Mods` **e** ativado por mundo
  (engrenagem do mundo → Mods). Sem ativar, nada acontece.
- Com a config padrão `SinglePlayerOnly=true`, os comandos só executam para
  quem a API do jogo identifica como **dono do servidor single-player**
  (`SingleplayerModule.isOwner`). Em servidor multiplayer, o menu recusa.
- Nenhum comando tem alvo: nada de kick/ban/teleporte/give em outros jogadores.
- Com `SinglePlayerOnly=false`, criativo, aventura e cura ficam disponíveis aos jogadores. Os comandos `op`/`desop` e a concessão automática de Admin continuam exclusivos do dono do single-player. Permissões concedidas anteriormente não são removidas automaticamente; revise as permissões do servidor.

## Instalação

Copie `HytaleSPMenu-1.0.0.jar` (da pasta `build\libs` após compilar, ou da
página de releases) para a pasta de mods do Hytale:

```
%APPDATA%\Hytale\UserData\Mods\HytaleSPMenu-1.0.0.jar
```

Depois ative **no seu mundo**:

1. Abra o Hytale e vá para a lista de mundos.
2. No seu mundo survival, clique na **engrenagem (⚙) → Mods**.
3. Ative o **SPMenu / spmenu** na lista e confirme.
4. Entre no mundo e digite `/spmenu` no chat.

## Como revogar / desinstalar

- Tirar o Admin sem desinstalar: `/spmenu desop` no jogo. Para evitar nova concessão ao entrar, desative `GrantAdminOnJoin` na configuração com o jogo fechado e reinicie. O Admin é gravado no `permissions.json` do mundo; remover o mod sozinho **não** revoga o grupo. Antes de desinstalar, use `/spmenu desop` se quiser revogar o Admin e não entre novamente com a concessão automática ativa. Em multiplayer, revise permissões preexistentes pelo gerenciamento nativo do servidor.
- Desinstalar: feche o jogo, apague o arquivo
  `HytaleSPMenu-1.0.0.jar` da pasta `UserData\Mods` e desative o mod nas
  configurações do mundo. Seu mundo continua intacto.

## Configuração (`spmenu_config.json`)

Gerada automaticamente na primeira carga do mod:

```json
{
  "EnableWelcomeMessage": true,
  "SinglePlayerOnly": true,
  "GrantAdminOnJoin": true
}
```

- `EnableWelcomeMessage`: mensagem `[SPMenu]...` ao entrar no mundo.
- `SinglePlayerOnly`: trava de segurança para ações comuns; Admin permanece exclusivo do dono do single-player.
- `GrantAdminOnJoin`: dar Admin local automaticamente ao dono ao entrar
  (equivalente a digitar `/spmenu op`); com `true`, uma revogação via
  `/spmenu desop` não impede nova concessão ao entrar.

## Reconstruir o mod (código-fonte)

Projeto Gradle + template oficial HytaleModding, Java 25.

Pré-requisito: **JDK 25** instalado (ex.: Temurin/Adoptium) e `JAVA_HOME`
apontando para ele.

```powershell
git clone <url-deste-repositorio> HytaleSPMenu
cd HytaleSPMenu
$env:JAVA_HOME = 'C:\caminho\para\jdk-25'
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
.\gradlew.bat build
# Resultado: build\libs\HytaleSPMenu-1.0.0.jar
```

Estrutura:

```
src/main/java/br/hytale/spmenu/
  SPMenuPlugin.java            ponto de entrada (registra comando + evento)
  commands/SPMenuCommand.java  /spmenu (criativo, adventure, heal, op, desop, status)
  events/SPMenuEvents.java     aviso ao entrar + Admin local do dono
  config/SPMenuConfig.java     config (SinglePlayerOnly, GrantAdminOnJoin...)
src/main/resources/manifest.json
```

## Compatibilidade

- Feito e testado carregando no `HytaleServer` **0.8.1** (build de teste com
  `runServer`: log `Enabled plugin SPMenu:spmenu`, sem erros do mod).
- O `manifest.json` declara `ServerVersion >=0.8.1 <0.9.0` de propósito:
  se o Hytale atualizar a API, o jogo **não** carrega um jar incompatível
  as cegas — basta recompilar com a nova versão e ajustar a faixa.

## Limitações conhecidas

- O menu é por **comandos de chat** (`/spmenu ...`), não uma janela gráfica —
  a API pública atual do Hytale para UI customizada de cliente é bem mais
  limitada; comandos são o caminho suportado e estável para plugins.
- Testado em mundo single-player local (Hytale 0.8.1): `/spmenu creative`,
  `/spmenu adventure`, `/spmenu op` e `/spmenu desop` funcionando, além da
  carga do mod no servidor (`Enabled plugin SPMenu:spmenu` no log).

## Checklist de regressão (testes manuais)

- [ ] Executar `./gradlew build` no Linux e `gradlew.bat build` no Windows.
- [ ] Dono do single-player: testar ajuda, status, criativo, aventura e aliases.
- [ ] Testar cura com vida parcial e cheia; sem componente de vida, não informar sucesso.
- [ ] Dono: testar `op` e `desop`, inclusive sem permissão Admin inicial.
- [ ] Com `GrantAdminOnJoin=true`, confirmar que Admin volta ao entrar; com `false`, confirmar que não volta após `desop`.
- [ ] Com `SinglePlayerOnly=true`, convidado não pode usar ações de alteração do jogo.
- [ ] Com `SinglePlayerOnly=false`, convidado pode usar ações comuns, mas nunca recebe Admin pelo menu ou ao entrar.
- [ ] Antes de desinstalar, revogar Admin e verificar as permissões do mundo.
