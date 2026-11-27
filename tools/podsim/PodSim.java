// Forge 4-player Commander sim with the pod's house rule (owner: turn-6 rule - nobody is eliminated until every player has started
// their 6th turn). Same game and log output as Forge's own 'sim' command; the only difference is that each player starts with the
// custom card 'Pod Turn Six Rule' (~/.forge/custom/cards) in the command zone when RULE=1.
// OURAI / THEIRAI env: Forge AI profile for our seat / the other seats (e.g. OURAI=Reckless attacks into trades).
// usage: java -cp forge.jar:. PodSim <seed> <clockSec> <rule 0|1> <deckDir> <deck1> <deck2> <deck3> <deck4>
import forge.model.FModel; import forge.game.*; import forge.game.player.RegisteredPlayer; import forge.deck.Deck;
import forge.player.GamePlayerUtil; import forge.item.PaperCard; import forge.item.IPaperCard; import java.util.*; import java.lang.reflect.Method;
public class PodSim {
  public static void main(String[] a) throws Exception {
    System.setProperty("java.awt.headless", "true"); forge.gui.GuiBase.setInterface(new forge.GuiDesktop());
    FModel.initialize(null, null);
    forge.util.MyRandom.setRandom(new Random(Long.parseLong(a[0])));
    GameRules rules = new GameRules(GameType.Commander); rules.setAppliedVariants(EnumSet.of(GameType.Commander)); rules.setGamesPerMatch(1);
    rules.setSimTimeout(Integer.parseInt(a[1]));
    boolean rule = a[2].equals("1"); String dir = a[3];
    Method load = forge.view.SimulateMatch.class.getDeclaredMethod("deckFromCommandLineParameter", String.class, GameType.class, String.class); load.setAccessible(true);
    PaperCard r = FModel.getMagicDb().getCommonCards().getCard("Pod Turn Six Rule");
    if (r == null) r = FModel.getMagicDb().getVariantCards().getCard("Pod Turn Six Rule");
    if (rule && r == null) throw new RuntimeException("rule card not found");
    List<RegisteredPlayer> ps = new ArrayList<>();
    for (int i = 4; i < 8; i++) {
      Deck d = (Deck) load.invoke(null, a[i] + ".dck", GameType.Commander, dir);
      RegisteredPlayer rp = RegisteredPlayer.forCommander(d);
      forge.LobbyPlayer lp = GamePlayerUtil.createAiPlayer("Ai(" + (i - 3) + ")-" + d.getName(), i - 4, (String) null);
      String prof = System.getenv(d.getName().startsWith("MY_") ? "OURAI" : "THEIRAI");      // AI profile per side: Default / Reckless / Cautious / Experimental
      if (prof != null && !prof.isEmpty()) { ((forge.ai.LobbyPlayerAi) lp).setAiProfile(prof); ((forge.ai.LobbyPlayerAi) lp).setRotateProfileEachGame(false); }
      rp.setPlayer(lp);
      if (rule) rp.addExtraCardsInCommandZone(Collections.singletonList((IPaperCard) r));
      ps.add(rp);
    }
    Match m = new Match(rules, ps, "PodSim");
    forge.view.SimulateMatch.simulateSingleMatch(m, 1, true);
    System.out.flush(); System.exit(0);
  }
}
