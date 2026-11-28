using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows one upgrade on the shop screen with its owned tier and the button that buys the next one</summary>
    public class UpgradeRow : MonoBehaviour
    {
        [SerializeField] private Shop _shop;
        [SerializeField] private Upgrades _upgrades;
        [SerializeField] private UpgradeType _upgrade;
        [Tooltip("Owned tier out of all, for example 2/4")]
        [SerializeField] private TMP_Text _tier;
        [Tooltip("Buys the next tier, disabled while the money is short, hidden at the last tier")]
        [SerializeField] private Button _buyButton;
        [Tooltip("Price of the next tier, on the buy button")]
        [SerializeField] private TMP_Text _price;

        private void OnEnable()
        {
            _buyButton.onClick.AddListener(OnBuyClicked);
        }

        private void OnDisable()
        {
            _buyButton.onClick.RemoveListener(OnBuyClicked);
        }

        public void Show()
        {
            _tier.text = $"{_upgrades.TierOf(_upgrade)}/{_upgrade.Tiers.Count}";
            // At the last tier there is nothing to buy -> a disabled price would say that more money is enough (game.md §9)
            bool isMaxed = _upgrades.IsMaxed(_upgrade);
            _buyButton.gameObject.SetActive(!isMaxed);
            if (isMaxed)
            {
                return;
            }
            _price.text = _upgrades.NextPrice(_upgrade).ToString();
            _buyButton.interactable = _shop.CanBuyUpgrade(_upgrade);
        }

        // A disabled button cannot be clicked -> the next tier exists and the money covers it
        private void OnBuyClicked()
        {
            _shop.BuyUpgrade(_upgrade);
        }
    }
}
