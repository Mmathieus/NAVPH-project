using UnityEngine;
using UnityEngine.InputSystem;

namespace MeineMine
{
    /// <summary>Gives every carrier his own slot in the HUD, all of them turn red when key 1 is rejected</summary>
    public class CarrierSlots : MonoBehaviour
    {
        [SerializeField] private Carriers _carriers;
        [Tooltip("Miner/Haul, 1 sends the basket, a rejection stays red while it is held")]
        [SerializeField] private InputActionReference _haul;
        [Tooltip("One slot per carrier up to the limit, from the left")]
        [SerializeField] private CarrierSlot[] _slots;

        private void OnEnable()
        {
            _carriers.CarriersRejected += OnCarriersRejected;
        }

        // The countdown and the route change without an event -> the slots are drawn every frame
        private void LateUpdate()
        {
            for (int i = 0; i < _slots.Length; i++)
            {
                if (i < _carriers.All.Count)
                {
                    Carrier carrier = _carriers.All[i];
                    // Only an idle carrier is crossed out, one on his trip comes back by the route he left on (game.md §9)
                    _slots[i].Show(carrier, carrier.IsIdle && !_carriers.HasRoute, _haul.action.IsPressed());
                }
                else
                {
                    _slots[i].Hide();
                }
            }
        }

        private void OnDisable()
        {
            _carriers.CarriersRejected -= OnCarriersRejected;
        }

        // No carrier is idle or none can come -> every slot turns red, the HUD does not tell which
        private void OnCarriersRejected()
        {
            for (int i = 0; i < _carriers.All.Count; i++)
            {
                _slots[i].Reject();
            }
        }
    }
}
