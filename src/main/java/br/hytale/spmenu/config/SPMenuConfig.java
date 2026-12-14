package br.hytale.spmenu.config;

import com.hypixel.hytale.codec.Codec;
import com.hypixel.hytale.codec.KeyedCodec;
import com.hypixel.hytale.codec.builder.BuilderCodec;

/**
 * Arquivo de configuracao do SPMenu (gerado na primeira execucao ao lado do mod).
 *
 * SinglePlayerOnly (padrao true): o menu so obedece ao dono do servidor
 * single-player (SingleplayerModule.isOwner). Se voce desligar isso, qualquer
 * jogador do servidor onde o mod estiver ativado podera usar as acoes comuns.
 * Acoes administrativas continuam exclusivas do dono do single-player.
 *
 * GrantAdminOnJoin (padrao true): ao entrar no mundo single-player, o dono
 * recebe automaticamente o grupo nativo "hytale:Admin" (equivalente ao /op),
 * o que libera os comandos nativos como /gamemode. Revogar com /spmenu desop.
 * Desative GrantAdminOnJoin para evitar que o grupo seja concedido novamente.
 */
public class SPMenuConfig {

    public static final BuilderCodec<SPMenuConfig> CODEC = BuilderCodec.builder(SPMenuConfig.class, SPMenuConfig::new)
            .append(
                    new KeyedCodec<>("EnableWelcomeMessage", Codec.BOOLEAN),
                    (cfg, value, extraInfo) -> cfg.enabledWelcomeMessage = value,
                    (cfg, extraInfo) -> cfg.enabledWelcomeMessage
            )
            .add()
            .append(
                    new KeyedCodec<>("SinglePlayerOnly", Codec.BOOLEAN),
                    (cfg, value, extraInfo) -> cfg.singlePlayerOnly = value,
                    (cfg, extraInfo) -> cfg.singlePlayerOnly
            )
            .add()
            .append(
                    new KeyedCodec<>("GrantAdminOnJoin", Codec.BOOLEAN),
                    (cfg, value, extraInfo) -> cfg.grantAdminOnJoin = value,
                    (cfg, extraInfo) -> cfg.grantAdminOnJoin
            )
            .add()
            .build();

    private boolean enabledWelcomeMessage = true;
    private boolean singlePlayerOnly = true;
    private boolean grantAdminOnJoin = true;

    private SPMenuConfig() {
    }

    public boolean isEnabledWelcomeMessage() {
        return enabledWelcomeMessage;
    }

    public boolean isSinglePlayerOnly() {
        return singlePlayerOnly;
    }

    public boolean isGrantAdminOnJoin() {
        return grantAdminOnJoin;
    }
}
