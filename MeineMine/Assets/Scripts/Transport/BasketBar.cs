using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the pieces in the basket on a bar with a count, red when full or when an action with it is rejected</summary>
    public class BasketBar : MonoBehaviour
    {
        [SerializeField] private Basket _basket;
        [SerializeField] private Bar _bar;

        private void OnEnable()
        {
            _basket.BasketChanged += OnBasketChanged;
            _basket.BasketRejected += OnBasketRejected;
        }

        // The basket announces only a change -> the bar draws the empty basket at the start itself
        private void Start()
        {
            OnBasketChanged();
        }

        private void OnDisable()
        {
            _basket.BasketChanged -= OnBasketChanged;
            _basket.BasketRejected -= OnBasketRejected;
        }

        private void OnBasketChanged()
        {
            _bar.Show((float)_basket.Count / _basket.Capacity, $"{_basket.Count}/{_basket.Capacity}", _basket.IsFull);
        }

        private void OnBasketRejected()
        {
            _bar.ShowRejected();
        }
    }
}
