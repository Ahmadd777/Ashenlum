using UnityEngine;

// A drawing of one area: every room it has shows faintly on the map before it has been walked.
[CreateAssetMenu(fileName = "Chart", menuName = "Ashenlum/Area Chart")]
public class AreaChart : ShopGood {
    // Scene name, the same one MapData uses.
    public string scene;
    public int price = 80;

    public override int PriceFor(GameRunProfile run) => price;
    public override bool SoldOut(GameRunProfile run) => run.ownedAreaMaps.Contains(scene);
    public override int OwnedCount(GameRunProfile run) => SoldOut(run) ? 1 : 0;
    public override int StockRemaining(GameRunProfile run) => SoldOut(run) ? 0 : 1;

    public override void Purchase(GameRunProfile run) {
        if (run.ownedAreaMaps.Add(scene)) Notification.Show(icon, DisplayName, description);
    }
}
