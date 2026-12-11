using UnityEngine;

namespace MeineMine
{
    /// <summary>Sells the next tier of an upgrade, carriers and pieces of supplies and treats the miner, all for money</summary>
    public class Shop : MonoBehaviour
    {
        [SerializeField] private Wallet _wallet;
        [SerializeField] private Upgrades _upgrades;
        [SerializeField] private Carriers _carriers;
        [SerializeField] private Inventory _inventory;
        [SerializeField] private Health _health;
        [Tooltip("Money per point of health, GDD 5.5")]
        [SerializeField] private int _treatmentPricePerPoint = 1;

        /// <summary>Price of the points the treatment heals now, while the money covers none the price of all missing ones</summary>
        public int TreatmentPrice => (CanTreat ? TreatmentPoints : MissingPoints) * _treatmentPricePerPoint;
        /// <summary>Health is not full and the money covers at least one point</summary>
        public bool CanTreat => TreatmentPoints > 0;
        public bool CanBuyCarrier => !_carriers.IsAtLimit && _wallet.CanPay(_carriers.NextPrice);
        // Points the treatment heals now: the missing ones, or fewer when the money does not cover them all
        private int TreatmentPoints => Mathf.Min(MissingPoints, _wallet.Money / _treatmentPricePerPoint);
        private int MissingPoints => _health.MaxPoints - _health.Points;

        public bool CanBuyUpgrade(UpgradeType upgrade)
        {
            return !_upgrades.IsMaxed(upgrade) && _wallet.CanPay(_upgrades.NextPrice(upgrade));
        }

        /// <summary>Pays for the next tier and raises the upgrade to it, the caller checks CanBuyUpgrade first</summary>
        public void BuyUpgrade(UpgradeType upgrade)
        {
            _wallet.Pay(_upgrades.NextPrice(upgrade));
            _upgrades.Buy(upgrade);
        }

        /// <summary>Pays for the next carrier and adds him, the caller checks CanBuyCarrier first</summary>
        public void BuyCarrier()
        {
            _wallet.Pay(_carriers.NextPrice);
            _carriers.Buy();
        }

        public bool CanBuySupply(SupplyType supply)
        {
            return !_inventory.IsAtLimit(supply) && _wallet.CanPay(supply.Price);
        }

        /// <summary>Pays for one piece and adds it to the inventory, the caller checks CanBuySupply first</summary>
        public void BuySupply(SupplyType supply)
        {
            _wallet.Pay(supply.Price);
            _inventory.Add(supply);
        }

        /// <summary>Heals TreatmentPoints for TreatmentPrice, the caller checks CanTreat first</summary>
        public void Treat()
        {
            // Paying lowers the money -> the points are counted before it
            int points = TreatmentPoints;
            _wallet.Pay(TreatmentPrice);
            _health.Heal(points);
        }
    }
}
