# HytaleSPMenu — single-player menu (commands + creative in survival)

HytaleSPMenu is a Java plugin for Hytale **0.8.1 (release)**. It is meant for **your own local world**. It is not a public-server cheat and it does not affect other people: the mod loads only in worlds where **you** enable it, and by default it only obeys the **owner of the single-player world**.

> In Hytale, the “survival” world you create in the launcher is called **Adventure** in the game configs. That is the mode this mod complements.

## Features

With the mod enabled in the world, type these commands in chat:

| Command | Effect |
|---|---|
| `/spmenu`, `/spmenu help`, or `/modmenu` | Shows the command menu |
| `/spmenu creative` (or `criativo`) | Switches to **creative** mode (flight and unlimited blocks) |
| `/spmenu adventure` (or `survival`) | Returns to **adventure/survival** mode |
| `/spmenu heal` | Restores health |
| `/spmenu op` | Grants local Admin (`hytale:Admin`) and unlocks the game’s **native** commands: `/gamemode creative`, `/gamemode adventure`, `/tp`, `/give`, and similar |
| `/spmenu desop` | Removes local Admin (`/spmenu` commands still work) |
| `/spmenu status` | Shows the current game mode, whether you are the single-player owner, and whether you have Admin |

`/modmenu` is a registered alias of `/spmenu`, so `/modmenu creative` and `/modmenu help` work the same way.

When you join a single-player world with the mod enabled, you receive `[SPMenu] Menu single-player ativo. Digite /spmenu...`. With the default config, local Admin is granted on join, so native `/gamemode creative` also works immediately.

Unauthorized players who run `/spmenu help` or `/spmenu status` while `SinglePlayerOnly` is enabled receive a blocked message instead of the menu or status output.

## Security (real single-player)

- The JAR must be in `UserData\Mods` **and** enabled per world (world gear icon → Mods). If the mod is not enabled, nothing happens.
- With the default `SinglePlayerOnly=true`, commands run only for the player the game API identifies as the **single-player server owner** (`SingleplayerModule.isOwner`). On a multiplayer server, the menu refuses to run.
- No command takes a target: there is no kick, ban, teleport, or give aimed at other players.
- With `SinglePlayerOnly=false`, creative, adventure, and heal become available to other players. The `op`/`desop` commands and automatic Admin grants stay exclusive to the single-player owner. Permissions granted earlier are not removed automatically; review the server permissions yourself.

## Installation

Copy `HytaleSPMenu-1.0.1.jar` (from `build\libs` after compiling, or from the releases page) into the Hytale mods folder:

```
%APPDATA%\Hytale\UserData\Mods\HytaleSPMenu-1.0.1.jar
```

Then enable it **in your world**:

1. Open Hytale and go to the world list.
2. On your survival world, click the **gear (⚙) → Mods**.
3. Enable **SPMenu / spmenu** in the list and confirm.
4. Enter the world and type `/spmenu` or `/modmenu` in chat.

## Revoking access and uninstalling

- To remove Admin without uninstalling, run `/spmenu desop` in game. To prevent Admin from being granted again on the next join, close the game, set `GrantAdminOnJoin` to `false` in the config, and restart. Admin is stored in the world’s `permissions.json`; removing the mod alone **does not** revoke the group. Before uninstalling, run `/spmenu desop` if you want to revoke Admin, and do not join again while automatic grant is still enabled. On multiplayer, review leftover permissions with the server’s native permission tools.
- To uninstall, close the game, delete `HytaleSPMenu-1.0.1.jar` from `UserData\Mods`, and disable the mod in the world settings. Your world stays intact.

## Configuration (`spmenu_config`)

The file `spmenu_config.json` is created automatically the first time the mod loads:

```json
{
  "EnableWelcomeMessage": true,
  "SinglePlayerOnly": true,
  "GrantAdminOnJoin": true
}
```

- `EnableWelcomeMessage`: shows the `[SPMenu]...` message when you join the world.
- `SinglePlayerOnly`: safety lock for ordinary actions. When this is enabled, the welcome message is sent only to the single-player owner. Admin remains exclusive to that owner even if this option is off.
- `GrantAdminOnJoin`: grants local Admin to the owner on join (the same as typing `/spmenu op`). When this is `true`, `/spmenu desop` does not prevent Admin from being granted again on the next join.

## Building from source

This is a Gradle project based on the official HytaleModding template, using Java 25.

Prerequisite: **JDK 25** installed (for example Temurin/Adoptium), with `JAVA_HOME` pointing at it.

```powershell
git clone https://github.com/evillabonadacosta-bit/HytaleSPMenu.git HytaleSPMenu
cd HytaleSPMenu
$env:JAVA_HOME = 'C:\path\to\jdk-25'
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"
.\gradlew.bat build
# Result: build\libs\HytaleSPMenu-1.0.1.jar
```

On Linux or macOS:

```bash
git clone https://github.com/evillabonadacosta-bit/HytaleSPMenu.git HytaleSPMenu
cd HytaleSPMenu
./gradlew build
# Result: build/libs/HytaleSPMenu-1.0.1.jar
```

Project layout:

```
src/main/java/br/hytale/spmenu/
  SPMenuPlugin.java            entry point (registers the command and event)
  commands/SPMenuCommand.java  /spmenu and /modmenu (creative, adventure, heal, op, desop, status)
  events/SPMenuEvents.java     join message + local Admin for the owner
  config/SPMenuConfig.java     config (SinglePlayerOnly, GrantAdminOnJoin, ...)
src/main/resources/manifest.json
```

## Compatibility

- Built and tested by loading on `HytaleServer` **0.8.1** (test run with `runServer`: log line `Enabled plugin SPMenu:spmenu`, with no errors from the mod).
- `manifest.json` declares `ServerVersion >=0.8.1 <0.9.0` on purpose: if Hytale updates the API, the game **will not** load an incompatible JAR blindly. Rebuild against the new version and adjust the range.

## Known limitations

- The menu is **chat commands** (`/spmenu ...` or `/modmenu ...`), not a graphical window. The current public Hytale API for custom client UI is much more limited; commands are the supported, stable path for plugins.
- Tested in a local single-player world (Hytale 0.8.1): `/spmenu creative`, `/spmenu adventure`, `/spmenu op`, and `/spmenu desop` work, and the mod loads on the server (`Enabled plugin SPMenu:spmenu` in the log).

## Manual in-game test checklist

- [ ] Run `./gradlew build` on Linux and `gradlew.bat build` on Windows.
- [ ] As the single-player owner, test help, status, creative, adventure, and the `/modmenu` alias.
- [ ] Confirm that creative/adventure report failure if the game mode does not actually change, and that `op`/`desop` report failure if Admin membership does not change.
- [ ] Test heal with partial and full health; without a health component, the mod must not report success.
- [ ] As the owner, test `op` and `desop`, including when Admin is not already granted.
- [ ] With `GrantAdminOnJoin=true`, confirm Admin returns on join; with `false`, confirm it stays off after `desop`.
- [ ] With `SinglePlayerOnly=true`, a guest cannot use game-changing actions, and `/spmenu help` or `/spmenu status` should show a blocked message instead of the menu.
- [ ] With `SinglePlayerOnly=true` and `EnableWelcomeMessage=true`, only the owner receives the welcome message.
- [ ] With `SinglePlayerOnly=false`, a guest can use ordinary actions, but never receives Admin from the menu or on join.
- [ ] Before uninstalling, revoke Admin and check the world’s permissions.
