using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the pieces in the basket on a bar with a count, red when the basket is full</summary>
    public class BasketBar : MonoBehaviour
    {
        [SerializeField] private Basket _basket;
        [SerializeField] private Bar _bar;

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
            _bar.Show((float)_basket.Count / _basket.Capacity, $"{_basket.Count}/{_basket.Capacity}", _basket.IsFull);
        }
    }
}
