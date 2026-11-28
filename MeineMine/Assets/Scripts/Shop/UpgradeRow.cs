using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows one upgrade on the shop screen with its bought tier and the button that buys the next one</summary>
    public class UpgradeRow : MonoBehaviour
    {
        [SerializeField] private Shop _shop;
        [SerializeField] private Upgrades _upgrades;
        [SerializeField] private UpgradeType _upgrade;
        [Tooltip("Icon of the bought tier, it grows with the tier")]
        [SerializeField] private Image _icon;
        [Tooltip("Icon of each tier from tier 1, the frames of the icon sheet of the upgrade")]
        [SerializeField] private Sprite[] _tierIcons;
        [Tooltip("One dot per tier from the left, full up to the bought tier")]
        [SerializeField] private Image[] _tierDots;
        [Tooltip("Dot of a bought tier, TierDot_0")]
        [SerializeField] private Sprite _fullDot;
        [Tooltip("Dot of a tier not bought yet, TierDot_1")]
        [SerializeField] private Sprite _emptyDot;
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
            // The icon and the full dots both show the bought tier, counted from 1 (game.md §9)
            int tier = _upgrades.TierOf(_upgrade);
            _icon.sprite = _tierIcons[tier - 1];
            for (int i = 0; i < _tierDots.Length; i++)
            {
                _tierDots[i].sprite = i < tier ? _fullDot : _emptyDot;
            }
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
