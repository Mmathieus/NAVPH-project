using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows the pieces in the basket as a bar with a count, red when the basket is full</summary>
    public class BasketBar : MonoBehaviour
    {
        [SerializeField] private Basket _basket;
        [Tooltip("Stretched over the bar background, its right edge follows the pieces")]
        [SerializeField] private Image _fill;
        [Tooltip("Pieces and capacity, for example 7/20")]
        [SerializeField] private TMP_Text _count;
        [SerializeField] private Color _color = Color.white;
        [Tooltip("Warning from the palette in GDD chapter 8")]
        [SerializeField] private Color _fullColor = new Color32(0xE8, 0x32, 0x3C, 0xFF);

        private void OnEnable()
        {
            _basket.BasketChanged += OnBasketChanged;
        }

        // The basket announces only a change -> the bar draws the empty basket at the start itself
        private void Start()
        {
            OnBasketChanged();
        }

        private void OnDisable()
        {
            _basket.BasketChanged -= OnBasketChanged;
        }

        private void OnBasketChanged()
        {
            // Anchors run from 0 to 1 across the background -> the right one sits at the share of the capacity
            _fill.rectTransform.anchorMax = new Vector2((float)_basket.Count / _basket.Capacity, 1f);
            _fill.color = _basket.IsFull ? _fullColor : _color;
            _count.text = $"{_basket.Count}/{_basket.Capacity}";
        }
    }
}
