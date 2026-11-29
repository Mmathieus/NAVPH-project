using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the upgrades, the carriers, the supplies and the treatment on the shop screen</summary>
    public class ShopScreen : MonoBehaviour
    {
        [SerializeField] private Wallet _wallet;
        [SerializeField] private Upgrades _upgrades;
        [SerializeField] private Carriers _carriers;
        [SerializeField] private Inventory _inventory;
        [SerializeField] private Health _health;
        [Tooltip("One row per upgrade, in the order of GDD 5.2")]
        [SerializeField] private UpgradeRow[] _upgradeRows;
        [SerializeField] private CarrierRow _carrierRow;
        [Tooltip("One row per supply, in the order of the HUD")]
        [SerializeField] private SupplyRow[] _supplyRows;
        [SerializeField] private TreatmentRow _treatmentRow;

        // The screen is off in the scene and turns on only when it opens -> it draws the shop as it is at that moment.
        // Every purchase changes the money and what it bought -> the screen redraws after both, in any order.
        private void OnEnable()
        {
            _wallet.MoneyChanged += OnMoneyChanged;
            _upgrades.UpgradeBought += OnUpgradeBought;
            _carriers.CarriersChanged += OnCarriersChanged;
            _inventory.InventoryChanged += OnInventoryChanged;
            _health.HealthChanged += OnHealthChanged;
            Draw();
        }

        private void OnDisable()
        {
            _wallet.MoneyChanged -= OnMoneyChanged;
            _upgrades.UpgradeBought -= OnUpgradeBought;
            _carriers.CarriersChanged -= OnCarriersChanged;
            _inventory.InventoryChanged -= OnInventoryChanged;
            _health.HealthChanged -= OnHealthChanged;
        }

        private void OnMoneyChanged()
        {
            Draw();
        }

        private void OnUpgradeBought(UpgradeType upgrade)
        {
            Draw();
        }

        private void OnCarriersChanged()
        {
            Draw();
        }

        private void OnInventoryChanged()
        {
            Draw();
        }

        private void OnHealthChanged()
        {
            Draw();
        }

        // The money decides every disabled button -> all rows redraw together.
        // The screen does not show the money, the HUD above it does (game.md §9).
        private void Draw()
        {
            foreach (UpgradeRow row in _upgradeRows)
            {
                row.Show();
            }
            _carrierRow.Show();
            foreach (SupplyRow row in _supplyRows)
            {
                row.Show();
            }
            _treatmentRow.Show();
        }
    }
}
