package br.hytale.spmenu.events;

import br.hytale.spmenu.SPMenuPlugin;
import br.hytale.spmenu.commands.SPMenuCommand;
import com.hypixel.hytale.component.Ref;
import com.hypixel.hytale.component.Store;
import com.hypixel.hytale.server.core.Message;
import com.hypixel.hytale.server.core.event.events.player.PlayerReadyEvent;
import com.hypixel.hytale.server.core.permissions.PermissionsModule;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

/**
 * Avisos ao entrar no mundo e Admin local automatico (somente dono do
 * single-player, somente se GrantAdminOnJoin estiver ligado na config).
 */
public class SPMenuEvents {

    public static void onPlayerReady(PlayerReadyEvent event) {
        Ref<EntityStore> ref = event.getPlayerRef();
        if (ref == null || !ref.isValid()) {
            return;
        }

        Store<EntityStore> store = ref.getStore();
        PlayerRef playerRef = store.getComponent(ref, PlayerRef.getComponentType());
        if (playerRef == null) {
            return;
        }

        if (shouldSendWelcome(playerRef)) {
            playerRef.sendMessage(Message.raw("[SPMenu] Menu single-player ativo. Digite /spmenu ou /modmenu para ver os comandos."));
        }

        if (SPMenuPlugin.getConfig().get().isGrantAdminOnJoin() && SPMenuCommand.isSingleplayerOwner(playerRef)) {
            boolean alreadyAdmin = PermissionsModule.get()
                    .getGroupsForUser(playerRef.getUuid())
                    .contains(SPMenuCommand.ADMIN_GROUP);
            if (!alreadyAdmin) {
                PermissionsModule.get().addUserToGroup(playerRef.getUuid(), SPMenuCommand.ADMIN_GROUP);
                playerRef.sendMessage(Message.raw("[SPMenu] Admin local ativado neste mundo (" + SPMenuCommand.ADMIN_GROUP + ")."));
                playerRef.sendMessage(Message.raw("[SPMenu] Você já pode usar /gamemode creative e os demais comandos nativos."));
                playerRef.sendMessage(Message.raw("[SPMenu] Para revogar o Admin: /spmenu desop (desative GrantAdminOnJoin para não receber novamente)"));
            }
        }
    }

    /**
     * A mensagem de boas-vindas respeita EnableWelcomeMessage. Com
     * SinglePlayerOnly ligado, só o dono do single-player a recebe.
     */
    static boolean shouldSendWelcome(PlayerRef playerRef) {
        if (!SPMenuPlugin.getConfig().get().isEnabledWelcomeMessage()) {
            return false;
        }
        if (SPMenuPlugin.getConfig().get().isSinglePlayerOnly()) {
            return SPMenuCommand.isSingleplayerOwner(playerRef);
        }
        return true;
    }
}
