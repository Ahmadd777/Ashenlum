using UnityEngine;

// Room for one more talisman. The price climbs, because each one is worth more than the last.
[CreateAssetMenu(fileName = "Talisman Slot", menuName = "Ashenlum/Talisman Slot")]
public class TalismanSlot : ShopGood {
    public int maxExtra = 2;
    public int baseCost = 300;
    public int costIncrease = 300;

    public override int PriceFor(GameRunProfile run) => PriceAfter(run, 0);
    public override int PriceAfter(GameRunProfile run, int extra) => baseCost + costIncrease * (run.extraTalismanSlots + extra);
    public override bool SoldOut(GameRunProfile run) => run.extraTalismanSlots >= maxExtra;
    public override int OwnedCount(GameRunProfile run) => run.extraTalismanSlots;
    public override int StockRemaining(GameRunProfile run) => Mathf.Max(0, maxExtra - run.extraTalismanSlots);
    public override void Purchase(GameRunProfile run) => run.AddTalismanSlot(this);
}
