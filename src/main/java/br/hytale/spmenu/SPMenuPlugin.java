package br.hytale.spmenu;

import br.hytale.spmenu.commands.SPMenuCommand;
import br.hytale.spmenu.config.SPMenuConfig;
import br.hytale.spmenu.events.SPMenuEvents;
import com.hypixel.hytale.server.core.event.events.player.PlayerReadyEvent;
import com.hypixel.hytale.server.core.plugin.JavaPlugin;
import com.hypixel.hytale.server.core.plugin.JavaPluginInit;
import com.hypixel.hytale.server.core.util.Config;

import javax.annotation.Nonnull;

/**
 * HytaleSPMenu - menu single-player para mundos Adventure/survival locais.
 *
 * Objetivo: permitir usar comandos e o modo criativo no seu proprio mundo,
 * sem ferramentas externas e sem afetar servidores ou jogadores de terceiros.
 * O mod so carrega nos mundos em que o dono o ativa (engrenagem do mundo > Mods).
 */
public class SPMenuPlugin extends JavaPlugin {

    private static Config<SPMenuConfig> config = null;

    public SPMenuPlugin(@Nonnull JavaPluginInit init) {
        super(init);
        config = this.withConfig("spmenu_config", SPMenuConfig.CODEC);
    }

    @Override
    protected void setup() {
        config.save();
        this.getCommandRegistry().registerCommand(new SPMenuCommand());
        this.getEventRegistry().registerGlobal(PlayerReadyEvent.class, SPMenuEvents::onPlayerReady);
    }

    public static Config<SPMenuConfig> getConfig() {
        return config;
    }
}
