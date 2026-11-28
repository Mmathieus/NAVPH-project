using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows one supply on the shop screen with its pieces and the button that buys one more</summary>
    public class SupplyRow : MonoBehaviour
    {
        [SerializeField] private Shop _shop;
        [SerializeField] private Inventory _inventory;
        [SerializeField] private SupplyType _supply;
        [Tooltip("Pieces in the inventory out of the limit, for example 14/20")]
        [SerializeField] private TMP_Text _count;
        [Tooltip("Buys one piece, disabled while the money is short or the supply is at its limit")]
        [SerializeField] private Button _buyButton;
        [Tooltip("Price of one piece, on the buy button")]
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
            _count.text = $"{_inventory.CountOf(_supply)}/{_supply.Limit}";
            _price.text = _supply.Price.ToString();
            _buyButton.interactable = _shop.CanBuySupply(_supply);
        }

        // A disabled button cannot be clicked -> the supply is under its limit and the money covers a piece
        private void OnBuyClicked()
        {
            _shop.BuySupply(_supply);
        }
    }
}
