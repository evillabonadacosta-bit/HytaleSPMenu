package br.hytale.spmenu.commands;

import br.hytale.spmenu.SPMenuPlugin;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.protocol.GameMode;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.command.system.CommandContext;
import com.hypixel.hytale.server.core.command.system.arguments.system.RequiredArg;
import com.hypixel.hytale.server.core.command.system.arguments.types.ArgTypes;
import com.hypixel.hytale.server.core.command.system.basecommands.AbstractPlayerCommand;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.modules.entitystats.EntityStatMap;
import com.hypixel.hytale.server.core.modules.entitystats.EntityStatValue;
import com.hypixel.hytale.server.core.modules.entitystats.asset.DefaultEntityStatTypes;
import com.hypixel.hytale.server.core.modules.singleplayer.SingleplayerModule;
import com.hypixel.hytale.server.core.permissions.PermissionsModule;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

import javax.annotation.Nonnull;
import java.util.Locale;

/**
 * Comando principal do mod: /spmenu [acao]
 *
 * Uso:
 *   /spmenu            -> mostra o menu (comando principal, sem argumentos)
 *   /spmenu creative   -> executa a acao (variante com 1 argumento posicional obrigatorio)
 *   /modmenu           -> alias registrado do mesmo comando
 *
 * Obs.: nesta versao do Hytale um OptionalArg so e aceito no formato
 * --acao=valor; por isso usamos variante de uso com argumento posicional.
 *
 * Seguranca: por padrao (SinglePlayerOnly=true) so o dono do servidor
 * single-player executa acoes que mudam o jogo. Nenhuma acao afeta outros
 * jogadores: nao ha alvo, nao ha teleporte/kick/ban de terceiros.
 */
public class SPMenuCommand extends AbstractPlayerCommand {

    /** Grupo nativo equivalente ao /op do Hytale. */
    public static final String ADMIN_GROUP = "hytale:Admin";

    /** Nome principal do comando. */
    public static final String COMMAND_NAME = "spmenu";

    /** Alias registrado junto com /spmenu. */
    public static final String COMMAND_ALIAS = "modmenu";

    public SPMenuCommand() {
        super(COMMAND_NAME, "Menu single-player: criativo, voltar ao survival, curar vida e Admin local");
        // Sem isso o Hytale exige a permissao gerada do comando e bloqueia
        // quem nao esta Admin (ex.: depois de /spmenu desop). A trava real
        // continua sendo isOwnerAllowed() dentro de cada acao.
        requireNoPermission();
        addAliases(COMMAND_ALIAS);
        addUsageVariant(new ActionCommand());
    }

    /**
     * true se o jogador pode usar as acoes comuns do menu.
     * Com SinglePlayerOnly ligado, apenas o dono do mundo single-player pode.
     */
    public static boolean isOwnerAllowed(PlayerRef playerRef) {
        if (playerRef == null) {
            return false;
        }
        if (!SPMenuPlugin.getConfig().get().isSinglePlayerOnly()) {
            return true;
        }
        return isSingleplayerOwner(playerRef);
    }

    /** Acoes administrativas sempre exigem o dono do single-player. */
    public static boolean isSingleplayerOwner(PlayerRef playerRef) {
        return playerRef != null && SingleplayerModule.isOwner(playerRef.getUuid());
    }

    @Override
    protected void execute(@Nonnull CommandContext ctx,
                           @Nonnull Store<EntityStore> store,
                           @Nonnull Ref<EntityStore> ref,
                           @Nonnull PlayerRef playerRef,
                           @Nonnull World world) {
        if (!checkAllowed(ctx, playerRef)) {
            return;
        }
        sendHelp(ctx);
    }

    /**
     * Variante: /spmenu <acao>  (ex.: /spmenu creative)
     * O construtor sem nome/comando e o padrao de variantes de uso do Hytale.
     */
    public static class ActionCommand extends AbstractPlayerCommand {

        private final RequiredArg<String> actionArg;

        public ActionCommand() {
            super("Acao do menu: creative, adventure, heal, op, desop ou status");
            requireNoPermission();
            this.actionArg = withRequiredArg("acao", "creative, adventure, heal, op, desop ou status", ArgTypes.STRING);
        }

        @Override
        protected void execute(@Nonnull CommandContext ctx,
                               @Nonnull Store<EntityStore> store,
                               @Nonnull Ref<EntityStore> ref,
                               @Nonnull PlayerRef playerRef,
                               @Nonnull World world) {
            String raw = actionArg.get(ctx);
            String action = raw == null ? "help" : raw.trim().toLowerCase(Locale.ROOT);

            switch (action) {
                case "help", "ajuda", "menu", "" -> {
                    if (!checkAllowed(ctx, playerRef)) return;
                    sendHelp(ctx);
                }
                case "status" -> {
                    if (!checkAllowed(ctx, playerRef)) return;
                    sendStatus(ctx, store, ref, playerRef);
                }
                case "creative", "criativo", "c" -> {
                    if (!checkAllowed(ctx, playerRef)) return;
                    if (applyGameMode(store, ref, GameMode.Creative)) {
                        ctx.sendMessage(Message.raw("[SPMenu] Modo CRIATIVO ativado. Você pode voar e colocar blocos ilimitados."));
                        ctx.sendMessage(Message.raw("[SPMenu] Para voltar ao survival: /spmenu adventure"));
                    } else {
                        ctx.sendMessage(Message.raw("[SPMenu] Não foi possível ativar o modo criativo."));
                    }
                }
                case "adventure", "aventura", "survival", "sobrevivencia", "a" -> {
                    if (!checkAllowed(ctx, playerRef)) return;
                    if (applyGameMode(store, ref, GameMode.Adventure)) {
                        ctx.sendMessage(Message.raw("[SPMenu] Modo AVENTURA (survival) ativado."));
                    } else {
                        ctx.sendMessage(Message.raw("[SPMenu] Não foi possível ativar o modo aventura."));
                    }
                }
                case "heal", "curar", "vida" -> {
                    if (!checkAllowed(ctx, playerRef)) return;
                    if (heal(store, ref)) {
                        ctx.sendMessage(Message.raw("[SPMenu] Vida cheia."));
                    } else {
                        ctx.sendMessage(Message.raw("[SPMenu] Não foi possível restaurar a vida."));
                    }
                }
                case "op", "admin" -> {
                    if (!checkAdminAllowed(ctx, playerRef)) return;
                    PermissionsModule.get().addUserToGroup(playerRef.getUuid(), ADMIN_GROUP);
                    if (hasAdminGroup(playerRef)) {
                        ctx.sendMessage(Message.raw("[SPMenu] Admin local ativado (" + ADMIN_GROUP + ")."));
                        ctx.sendMessage(Message.raw("[SPMenu] Agora você pode usar os comandos nativos: /gamemode creative, /gamemode adventure, /tp, /give ..."));
                        ctx.sendMessage(Message.raw("[SPMenu] Para revogar depois: /spmenu desop"));
                    } else {
                        ctx.sendMessage(Message.raw("[SPMenu] Não foi possível ativar o Admin local."));
                    }
                }
                case "desop", "unop", "removeop" -> {
                    if (!checkAdminAllowed(ctx, playerRef)) return;
                    PermissionsModule.get().removeUserFromGroup(playerRef.getUuid(), ADMIN_GROUP);
                    if (!hasAdminGroup(playerRef)) {
                        ctx.sendMessage(Message.raw("[SPMenu] Admin local removido. O menu (/spmenu) continua funcionando, mas comandos nativos (/gamemode, /tp...) pedem Admin de novo: /spmenu op"));
                        if (SPMenuPlugin.getConfig().get().isGrantAdminOnJoin()) {
                            ctx.sendMessage(Message.raw("[SPMenu] Admin automático continua ativo: desative GrantAdminOnJoin na config antes de entrar novamente para evitar nova concessão."));
                        }
                    } else {
                        ctx.sendMessage(Message.raw("[SPMenu] Não foi possível remover o Admin local."));
                    }
                }
                default -> {
                    if (!checkAllowed(ctx, playerRef)) return;
                    ctx.sendMessage(Message.raw("[SPMenu] Ação desconhecida: " + action));
                    sendHelp(ctx);
                }
            }
        }
    }

    private static boolean checkAllowed(CommandContext ctx, PlayerRef playerRef) {
        if (isOwnerAllowed(playerRef)) {
            return true;
        }
        ctx.sendMessage(Message.raw("[SPMenu] Bloqueado: este menu só funciona para o dono do mundo single-player."));
        ctx.sendMessage(Message.raw("[SPMenu] Em servidor multiplayer ele fica desativado para não afetar outros jogadores."));
        return false;
    }

    private static boolean checkAdminAllowed(CommandContext ctx, PlayerRef playerRef) {
        if (isSingleplayerOwner(playerRef)) {
            return true;
        }
        ctx.sendMessage(Message.raw("[SPMenu] Bloqueado: comandos Admin são exclusivos do dono do single-player."));
        return false;
    }

    private static boolean applyGameMode(Store<EntityStore> store, Ref<EntityStore> ref, GameMode expected) {
        Player.setGameMode(ref, expected, store);
        Player player = store.getComponent(ref, Player.getComponentType());
        return player != null && player.getGameMode() == expected;
    }

    private static boolean hasAdminGroup(PlayerRef playerRef) {
        return PermissionsModule.get().getGroupsForUser(playerRef.getUuid()).contains(ADMIN_GROUP);
    }

    private static boolean heal(Store<EntityStore> store, Ref<EntityStore> ref) {
        EntityStatMap stats = store.getComponent(ref, EntityStatMap.getComponentType());
        if (stats == null) {
            return false;
        }
        int healthIdx = DefaultEntityStatTypes.getHealth();
        EntityStatValue health = stats.get(healthIdx);
        if (health == null) {
            return false;
        }
        float missing = health.getMax() - health.get();
        if (missing > 0) {
            stats.addStatValue(healthIdx, missing);
        }
        EntityStatValue updatedHealth = stats.get(healthIdx);
        return updatedHealth != null && updatedHealth.get() >= updatedHealth.getMax();
    }

    private static void sendStatus(CommandContext ctx, Store<EntityStore> store, Ref<EntityStore> ref, PlayerRef playerRef) {
        Player player = store.getComponent(ref, Player.getComponentType());
        String mode = player == null ? "?" : player.getGameMode().name();
        boolean admin = hasAdminGroup(playerRef);
        boolean owner = isSingleplayerOwner(playerRef);
        ctx.sendMessage(Message.raw("[SPMenu] Status: modo=" + mode
                + " | dono do single-player=" + owner
                + " | admin local=" + admin
                + " | menu liberado=" + isOwnerAllowed(playerRef)));
    }

    private static void sendHelp(CommandContext ctx) {
        ctx.sendMessage(Message.raw("[SPMenu] Menu single-player (uso local, só para o dono do mundo):"));
        ctx.sendMessage(Message.raw("[SPMenu] Comandos registrados: /" + COMMAND_NAME + " e /" + COMMAND_ALIAS + " (alias)."));
        ctx.sendMessage(Message.raw("[SPMenu] /spmenu creative   -> entra no modo criativo (voa, blocos ilimitados)"));
        ctx.sendMessage(Message.raw("[SPMenu] /spmenu adventure  -> volta para o modo aventura/survival"));
        ctx.sendMessage(Message.raw("[SPMenu] /spmenu heal       -> restaura a vida"));
        ctx.sendMessage(Message.raw("[SPMenu] /spmenu op         -> ativa Admin local e libera os comandos nativos (/gamemode, /tp, /give...)"));
        ctx.sendMessage(Message.raw("[SPMenu] /spmenu desop      -> remove o Admin local"));
        ctx.sendMessage(Message.raw("[SPMenu] /spmenu status     -> mostra modo atual e permissões"));
        ctx.sendMessage(Message.raw("[SPMenu] Também é possível usar /" + COMMAND_ALIAS + " no lugar de /" + COMMAND_NAME + "."));
    }
}
