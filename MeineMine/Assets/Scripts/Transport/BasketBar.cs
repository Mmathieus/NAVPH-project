using UnityEngine;
using UnityEngine.InputSystem;

namespace MeineMine
{
    /// <summary>Shows the pieces in the basket on a bar with a count, red when full or when an action with it is rejected</summary>
    public class BasketBar : MonoBehaviour
    {
        [SerializeField] private Basket _basket;
        [SerializeField] private Bar _bar;
        [Tooltip("Miner/Interact, E unloads the basket, a rejection stays red while it is held")]
        [SerializeField] private InputActionReference _interact;
        [Tooltip("Miner/Haul, C sends the basket, a rejection of an empty one stays red while it is held")]
        [SerializeField] private InputActionReference _haul;
        [Tooltip("Red over the bar background under the fill, the fill of an empty basket would not show it")]
        [SerializeField] private RejectedOverlay _rejectedOverlay;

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

        // The overlay shows only after a rejection -> a held key without one changes nothing
        private void LateUpdate()
        {
            _rejectedOverlay.IsHeld = _interact.action.IsPressed() || _haul.action.IsPressed();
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
            _rejectedOverlay.Show();
        }
    }
}
