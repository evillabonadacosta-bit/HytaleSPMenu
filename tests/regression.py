"""Compile and exercise the actual plugin sources against isolated Hytale API doubles.

Requires Python 3 and a JDK (21+ for this suite). No network or external test
dependencies. The doubles are created only in a temporary directory and are
never packaged with the mod. This checks plugin logic, not Hytale integration.
"""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
H = "com.hypixel.hytale."
STUBS = {
    "javax.annotation.Nonnull": "public @interface Nonnull {}",
    H+"component.Ref": """public class Ref<T> {
        private final Store<T> store; private final boolean valid;
        public Ref(Store<T> store, boolean valid) { this.store=store; this.valid=valid; }
        public boolean isValid() { return valid; }
        public Store<T> getStore() { return store; }
    }""",
    H+"component.Store": """public class Store<T> {
        private final java.util.Map<Class<?>,Object> components=new java.util.HashMap<>();
        public <C> void put(Class<C> type, C value) { components.put(type,value); }
        public <C> C getComponent(Ref<T> ref, Class<C> type) { return type.cast(components.get(type)); }
    }""",
    H+"protocol.GameMode": "public enum GameMode { Creative, Adventure }",
    H+"server.core.Message": """public record Message(String text) {
        public static Message raw(String text) { return new Message(text); }
    }""",
    H+"server.core.command.system.CommandContext": """public class CommandContext {
        public final String action; public final java.util.List<String> messages=new java.util.ArrayList<>();
        public CommandContext(String action) { this.action=action; }
        public void sendMessage(com.hypixel.hytale.server.core.Message m) { messages.add(m.text()); }
    }""",
    H+"server.core.command.system.arguments.system.RequiredArg": """public class RequiredArg<T> {
        public T get(com.hypixel.hytale.server.core.command.system.CommandContext c) { return (T)c.action; }
    }""",
    H+"server.core.command.system.arguments.types.ArgTypes": """public class ArgTypes {
        public static final Class<String> STRING=String.class;
    }""",
    H+"server.core.command.system.basecommands.AbstractPlayerCommand": """import com.hypixel.hytale.component.*;
        import com.hypixel.hytale.server.core.command.system.CommandContext;
        import com.hypixel.hytale.server.core.command.system.arguments.system.RequiredArg;
        import com.hypixel.hytale.server.core.universe.PlayerRef;
        import com.hypixel.hytale.server.core.universe.world.World;
        import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
        public abstract class AbstractPlayerCommand {
            public final java.util.List<String> aliases=new java.util.ArrayList<>();
            public AbstractPlayerCommand(String... names) {}
            protected void requireNoPermission() {}
            protected void addAliases(String... values) { aliases.addAll(java.util.List.of(values)); }
            protected void addUsageVariant(AbstractPlayerCommand command) {}
            protected <T> RequiredArg<T> withRequiredArg(String n,String d,Class<T> type) {return new RequiredArg<>();}
            protected abstract void execute(CommandContext c,Store<EntityStore> s,Ref<EntityStore> r,PlayerRef p,World w);
            public void invoke(CommandContext c,Store<EntityStore> s,Ref<EntityStore> r,PlayerRef p,World w) {execute(c,s,r,p,w);}
        }""",
    H+"server.core.entity.entities.Player": """import com.hypixel.hytale.component.*;
        import com.hypixel.hytale.protocol.GameMode;
        import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
        public class Player {
            private GameMode mode=GameMode.Adventure;
            public static boolean applyModeChanges=true;
            public static Class<Player> getComponentType() { return Player.class; }
            public GameMode getGameMode() { return mode; }
            public static void setGameMode(Ref<EntityStore> ref,GameMode mode,Store<EntityStore> store) {
                if(applyModeChanges) store.getComponent(ref,Player.class).mode=mode;
            }
        }""",
    H+"server.core.modules.entitystats.EntityStatValue": """public class EntityStatValue {
        public float value; private final float max;
        public EntityStatValue(float value,float max) {this.value=value;this.max=max;}
        public float get() {return value;} public float getMax() {return max;}
    }""",
    H+"server.core.modules.entitystats.EntityStatMap": """public class EntityStatMap {
        public EntityStatValue health; public boolean acceptChanges=true; public int calls=0;
        public EntityStatMap(EntityStatValue health) {this.health=health;}
        public static Class<EntityStatMap> getComponentType(){return EntityStatMap.class;}
        public EntityStatValue get(int index){return health;}
        public void addStatValue(int index,float amount){calls++;if(acceptChanges)health.value=Math.min(health.getMax(),health.value+amount);}
    }""",
    H+"server.core.modules.entitystats.asset.DefaultEntityStatTypes": "public class DefaultEntityStatTypes {public static int getHealth(){return 0;}}",
    H+"server.core.modules.singleplayer.SingleplayerModule": """public class SingleplayerModule {
        public static java.util.UUID owner;
        public static boolean isOwner(java.util.UUID id){return id.equals(owner);}
    }""",
    H+"server.core.permissions.PermissionsModule": """public class PermissionsModule {
        private static final PermissionsModule INSTANCE=new PermissionsModule();
        private final java.util.Map<java.util.UUID,java.util.Set<String>> groups=new java.util.HashMap<>();
        public int grants=0;
        public boolean applyChanges=true;
        public static PermissionsModule get(){return INSTANCE;}
        public java.util.Set<String> getGroupsForUser(java.util.UUID id){return groups.computeIfAbsent(id,k->new java.util.HashSet<>());}
        public void addUserToGroup(java.util.UUID id,String group){grants++;if(applyChanges)getGroupsForUser(id).add(group);}
        public void removeUserFromGroup(java.util.UUID id,String group){if(applyChanges)getGroupsForUser(id).remove(group);}
        public void reset(){groups.clear();grants=0;applyChanges=true;}
    }""",
    H+"server.core.universe.PlayerRef": """public class PlayerRef {
        private final java.util.UUID id=java.util.UUID.randomUUID();
        public final java.util.List<String> messages=new java.util.ArrayList<>();
        public java.util.UUID getUuid(){return id;}
        public static Class<PlayerRef> getComponentType(){return PlayerRef.class;}
        public void sendMessage(com.hypixel.hytale.server.core.Message m){messages.add(m.text());}
    }""",
    H+"server.core.universe.world.World": "public class World {}",
    H+"server.core.universe.world.storage.EntityStore": "public class EntityStore {}",
    H+"server.core.event.events.player.PlayerReadyEvent": """import com.hypixel.hytale.component.Ref;
        import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;
        public record PlayerReadyEvent(Ref<EntityStore> playerRef){
            public Ref<EntityStore> getPlayerRef(){return playerRef;}
        }""",
    H+"codec.Codec": "public class Codec<T>{public static final Codec<Boolean> BOOLEAN=new Codec<>();}",
    H+"codec.KeyedCodec": "public record KeyedCodec<T>(String key,Codec<T> codec){}",
    H+"codec.builder.BuilderCodec": """import com.hypixel.hytale.codec.KeyedCodec;
        public class BuilderCodec<T>{
            public final java.util.function.Supplier<T> factory;
            private BuilderCodec(java.util.function.Supplier<T> factory){this.factory=factory;}
            public static <T> BuilderCodec<T> builder(Class<T> type,java.util.function.Supplier<T> factory){return new BuilderCodec<>(factory);}
            public interface Setter<T,V>{void set(T object,V value,Object extra);}
            public <V> BuilderCodec<T> append(KeyedCodec<V> key,Setter<T,V> setter,java.util.function.BiFunction<T,Object,V> getter){return this;}
            public BuilderCodec<T> add(){return this;}
            public BuilderCodec<T> build(){return this;}
        }""",
    H+"server.core.util.Config": """public class Config<T>{
        private final T value; public Config(T value){this.value=value;}
        public T get(){return value;} public void save(){}
    }""",
    H+"server.core.plugin.JavaPluginInit": "public class JavaPluginInit {}",
    H+"server.core.plugin.JavaPlugin": """import com.hypixel.hytale.codec.builder.BuilderCodec;
        import com.hypixel.hytale.server.core.util.Config;
        import com.hypixel.hytale.server.core.command.system.basecommands.AbstractPlayerCommand;
        public class JavaPlugin {
            public JavaPlugin(JavaPluginInit init){}
            protected void setup(){}
            protected <T> Config<T> withConfig(String name,BuilderCodec<T> codec){return new Config<>(codec.factory.get());}
            public static class CommandRegistry {public void registerCommand(AbstractPlayerCommand c){}}
            public static class EventRegistry {public <T> void registerGlobal(Class<T> c,java.util.function.Consumer<T> handler){}}
            public CommandRegistry getCommandRegistry(){return new CommandRegistry();}
            public EventRegistry getEventRegistry(){return new EventRegistry();}
        }""",
}

HARNESS = """
import br.hytale.spmenu.SPMenuPlugin;
import br.hytale.spmenu.commands.SPMenuCommand;
import br.hytale.spmenu.config.SPMenuConfig;
import br.hytale.spmenu.events.SPMenuEvents;
import com.hypixel.hytale.component.*;
import com.hypixel.hytale.protocol.GameMode;
import com.hypixel.hytale.server.core.command.system.CommandContext;
import com.hypixel.hytale.server.core.entity.entities.Player;
import com.hypixel.hytale.server.core.event.events.player.PlayerReadyEvent;
import com.hypixel.hytale.server.core.modules.entitystats.*;
import com.hypixel.hytale.server.core.modules.singleplayer.SingleplayerModule;
import com.hypixel.hytale.server.core.permissions.PermissionsModule;
import com.hypixel.hytale.server.core.plugin.JavaPluginInit;
import com.hypixel.hytale.server.core.universe.PlayerRef;
import com.hypixel.hytale.server.core.universe.world.World;
import com.hypixel.hytale.server.core.universe.world.storage.EntityStore;

public class Regression {
    static final String ADMIN=SPMenuCommand.ADMIN_GROUP;
    static final PermissionsModule P=PermissionsModule.get();
    static final PlayerRef OWNER=new PlayerRef(), GUEST=new PlayerRef();
    static final SPMenuCommand MENU=new SPMenuCommand();
    static final SPMenuCommand.ActionCommand ACTION=new SPMenuCommand.ActionCommand();
    static int passed=0;
    static class Fixture {
        final Store<EntityStore> store=new Store<>();
        final Ref<EntityStore> ref=new Ref<>(store,true);
        final Player player=new Player();
        final PlayerRef who;
        Fixture(PlayerRef who){this.who=who;store.put(Player.class,player);store.put(PlayerRef.class,who);}
        CommandContext run(String action){
            CommandContext c=new CommandContext(action);
            ACTION.invoke(c,store,ref,who,new World());return c;
        }
        CommandContext menu(){
            CommandContext c=new CommandContext(null);
            MENU.invoke(c,store,ref,who,new World());return c;
        }
        void ready(){SPMenuEvents.onPlayerReady(new PlayerReadyEvent(ref));}
    }
    static void check(boolean result,String name){
        if(!result)throw new AssertionError(name);
        passed++;System.out.println("PASS "+name);
    }
    static boolean msg(CommandContext c,String text){return c.messages.stream().anyMatch(s->s.contains(text));}
    static boolean playerMsg(PlayerRef who,int from,String text){
        return who.messages.subList(from,who.messages.size()).stream().anyMatch(s->s.contains(text));
    }
    static boolean admin(PlayerRef who){return P.getGroupsForUser(who.getUuid()).contains(ADMIN);}
    static void config(String field,boolean value)throws Exception{
        var f=SPMenuConfig.class.getDeclaredField(field);f.setAccessible(true);f.setBoolean(SPMenuPlugin.getConfig().get(),value);
    }
    public static void main(String[] args)throws Exception{
        new SPMenuPlugin(new JavaPluginInit());
        SingleplayerModule.owner=OWNER.getUuid();
        var cfg=SPMenuPlugin.getConfig().get();
        Fixture owner=new Fixture(OWNER),guest=new Fixture(GUEST);
        check(cfg.isSinglePlayerOnly()&&cfg.isGrantAdminOnJoin()&&cfg.isEnabledWelcomeMessage(),"safe owner-only defaults");
        check(!SPMenuCommand.isOwnerAllowed(null)&&!SPMenuCommand.isSingleplayerOwner(null),"null player denied");
        check(MENU.aliases.contains("modmenu"),"command alias retained");
        check(msg(owner.run("help"),"/spmenu creative")&&msg(owner.run("help"),"/modmenu"),"help lists commands and alias");
        check(msg(owner.menu(),"/modmenu"),"bare command shows help with alias");
        check(msg(owner.run(null),"/spmenu creative"),"missing action shows help");
        check(msg(owner.run("invalid"),"Ação desconhecida"),"unknown command");
        check(msg(guest.run("help"),"Bloqueado")&&!msg(guest.run("help"),"/spmenu creative"),"guest help denied by default");
        check(msg(guest.menu(),"Bloqueado")&&!msg(guest.menu(),"/spmenu creative"),"guest bare menu denied by default");
        check(msg(guest.run("status"),"Bloqueado")&&!msg(guest.run("status"),"Status:"),"guest status denied by default");
        owner.run("  CRIATIVO  ");
        check(owner.player.getGameMode()==GameMode.Creative,"owner creative and normalization");
        check(msg(owner.run("creative"),"Modo CRIATIVO ativado"),"creative success after confirmation");
        owner.run("survival");
        check(owner.player.getGameMode()==GameMode.Adventure,"owner adventure alias");
        check(msg(owner.run("adventure"),"Modo AVENTURA"),"adventure success after confirmation");
        Player.applyModeChanges=false;
        check(msg(owner.run("creative"),"Não foi possível ativar o modo criativo")&&owner.player.getGameMode()==GameMode.Adventure,"rejected creative change reports failure");
        Player.applyModeChanges=true;
        owner.run("creative");
        Player.applyModeChanges=false;
        check(msg(owner.run("adventure"),"Não foi possível ativar o modo aventura")&&owner.player.getGameMode()==GameMode.Creative,"rejected adventure change reports failure");
        Player.applyModeChanges=true;
        owner.run("adventure");
        check(owner.player.getGameMode()==GameMode.Adventure,"adventure restored after confirmation tests");
        check(msg(guest.run("creative"),"Bloqueado")&&guest.player.getGameMode()==GameMode.Adventure,"guest creative denied by default");
        check(msg(guest.run("op"),"Bloqueado")&&!admin(GUEST),"guest op denied by default");
        check(msg(guest.run("heal"),"Bloqueado"),"guest heal denied by default");
        owner.run("op");
        check(admin(OWNER),"owner manual op");
        check(msg(owner.run("op"),"Admin local ativado"),"op success after membership confirmation");
        check(msg(owner.run("status"),"admin local=true"),"status shows Admin");
        check(msg(owner.run("desop"),"GrantAdminOnJoin")&&!admin(OWNER),"owner desop warns about automatic grant");
        check(msg(owner.run("desop"),"Admin local removido")&&!admin(OWNER),"desop success after membership confirmation");
        P.applyChanges=false;
        check(msg(owner.run("op"),"Não foi possível ativar o Admin local")&&!admin(OWNER),"rejected op reports failure");
        P.applyChanges=true;
        owner.run("op");
        P.applyChanges=false;
        check(msg(owner.run("desop"),"Não foi possível remover o Admin local")&&admin(OWNER),"rejected desop reports failure");
        P.applyChanges=true;
        owner.run("desop");
        owner.ready();
        check(admin(OWNER),"automatic Admin on rejoin when enabled");
        int grants=P.grants;owner.ready();
        check(P.grants==grants,"ready does not grant Admin twice");
        config("grantAdminOnJoin",false);owner.run("desop");owner.ready();
        check(!admin(OWNER),"no automatic Admin after opt-out");
        config("enabledWelcomeMessage",true);config("singlePlayerOnly",true);config("grantAdminOnJoin",false);
        int ownerWelcome=OWNER.messages.size();
        owner.ready();
        check(playerMsg(OWNER,ownerWelcome,"Menu single-player ativo"),"owner receives welcome when SinglePlayerOnly");
        int guestWelcome=GUEST.messages.size();
        guest.ready();
        check(GUEST.messages.size()==guestWelcome,"guest does not receive welcome when SinglePlayerOnly");
        config("singlePlayerOnly",false);config("grantAdminOnJoin",true);
        check(msg(guest.run("help"),"/modmenu"),"guest help allowed on opt-in");
        check(msg(guest.run("status"),"Status:"),"guest status allowed on opt-in");
        guestWelcome=GUEST.messages.size();
        guest.ready();
        check(playerMsg(GUEST,guestWelcome,"Menu single-player ativo"),"guest receives welcome when SinglePlayerOnly is off");
        guest.run("creative");
        check(guest.player.getGameMode()==GameMode.Creative,"guest common commands allowed on opt-in");
        guest.run("adventure");
        check(guest.player.getGameMode()==GameMode.Adventure,"guest adventure allowed on opt-in");
        check(msg(guest.run("admin"),"Bloqueado")&&!admin(GUEST),"guest admin alias denied even on opt-in");
        guest.ready();
        check(!admin(GUEST),"guest automatic Admin denied even on opt-in");
        P.addUserToGroup(GUEST.getUuid(),ADMIN);
        check(msg(guest.run("desop"),"Bloqueado")&&admin(GUEST),"preexisting guest Admin unchanged");
        SingleplayerModule.owner=null;
        check(msg(owner.run("op"),"Bloqueado")&&!admin(OWNER),"dedicated server cannot grant Admin");
        owner.ready();
        check(!admin(OWNER),"dedicated server ready cannot grant Admin");
        SingleplayerModule.owner=OWNER.getUuid();
        var health=new EntityStatValue(20,100);
        var stats=new EntityStatMap(health);owner.store.put(EntityStatMap.class,stats);
        check(msg(owner.run("heal"),"Vida cheia")&&health.get()==100&&stats.calls==1,"heal restores partial health");
        check(msg(owner.run("vida"),"Vida cheia")&&stats.calls==1,"heal at full health is no-op");
        owner.store.put(EntityStatMap.class,null);
        check(msg(owner.run("heal"),"Não foi possível"),"missing stats reports failure");
        owner.store.put(EntityStatMap.class,new EntityStatMap(null));
        check(msg(owner.run("heal"),"Não foi possível"),"missing health reports failure");
        stats=new EntityStatMap(new EntityStatValue(20,100));stats.acceptChanges=false;
        owner.store.put(EntityStatMap.class,stats);
        check(msg(owner.run("heal"),"Não foi possível")&&stats.health.get()==20,"rejected health update reports failure");
        config("enabledWelcomeMessage",false);config("grantAdminOnJoin",false);config("singlePlayerOnly",true);
        int messages=OWNER.messages.size();owner.ready();
        check(OWNER.messages.size()==messages,"welcome opt-out");
        P.reset();
        SPMenuEvents.onPlayerReady(new PlayerReadyEvent(null));
        SPMenuEvents.onPlayerReady(new PlayerReadyEvent(new Ref<>(owner.store,false)));
        owner.store.put(PlayerRef.class,null);owner.ready();
        check(P.grants==0,"null invalid and missing player events are safe");
        System.out.println("PASS "+passed+" regression checks (simulated API)");
    }
}
"""

def main():
    with tempfile.TemporaryDirectory(prefix="spmenu-regression-") as temp:
        base = Path(temp)
        sources = []
        for name, body in STUBS.items():
            package, cls = name.rsplit(".", 1)
            dest = base / Path(*name.split(".")).with_suffix(".java")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text("package " + package + ";\n" + body, encoding="utf-8")
            sources.append(dest)
        harness = base / "Regression.java"
        harness.write_text(HARNESS, encoding="utf-8")
        sources.extend(sorted((ROOT / "src/main/java").rglob("*.java")))
        sources.append(harness)
        output = base / "classes"
        output.mkdir()
        subprocess.run(["javac", "-encoding", "UTF-8", "-d", str(output), *map(str, sources)], check=True)
        subprocess.run(["java", "-cp", str(output), "Regression"], check=True)

if __name__ == "__main__":
    main()
