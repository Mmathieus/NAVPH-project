using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows the carriers on the shop screen, bought out of the limit, and the button that buys the next one</summary>
    public class CarrierRow : MonoBehaviour
    {
        [SerializeField] private Shop _shop;
        [SerializeField] private Carriers _carriers;
        [Tooltip("Carriers bought out of the limit, for example 3/4")]
        [SerializeField] private TMP_Text _count;
        [Tooltip("Buys the next carrier, disabled while the money is short, hidden at the limit")]
        [SerializeField] private Button _buyButton;
        [Tooltip("Price of the next carrier, on the buy button")]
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
            // Carriers are pieces, not tiers -> a count like a supply, not dots like an upgrade (game.md §9)
            _count.text = $"{_carriers.All.Count}/{Carriers.Limit}";
            // At the limit there is nothing to buy -> a disabled price would say that more money is enough (game.md §9)
            _buyButton.gameObject.SetActive(!_carriers.IsAtLimit);
            if (_carriers.IsAtLimit)
            {
                return;
            }
            _price.text = _carriers.NextPrice.ToString();
            _buyButton.interactable = _shop.CanBuyCarrier;
        }

        // A disabled button cannot be clicked -> the carriers are under the limit and the money covers the next one
        private void OnBuyClicked()
        {
            _shop.BuyCarrier();
        }
    }
}
