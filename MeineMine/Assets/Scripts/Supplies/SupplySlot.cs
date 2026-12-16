using TMPro;
using UnityEngine;
using UnityEngine.InputSystem;

namespace MeineMine
{
    /// <summary>Shows the pieces of one supply in the inventory, red when an action with it is rejected</summary>
    public class SupplySlot : MonoBehaviour
    {
        [SerializeField] private Inventory _inventory;
        [SerializeField] private SupplyType _supply;
        [Tooltip("Action of the supply, for example Miner/PlaceTorch")]
        [SerializeField] private InputActionReference _key;
        [SerializeField] private TMP_Text _count;
        [SerializeField] private RejectedOverlay _rejectedOverlay;

        private void OnEnable()
        {
            _inventory.InventoryChanged += OnInventoryChanged;
            _inventory.SupplyRejected += OnSupplyRejected;
        }

        // The inventory announces only a change -> the slot draws the starting pieces itself
        private void Start()
        {
            OnInventoryChanged();
        }

        // The overlay shows only after a rejection -> a held key without one changes nothing
        private void LateUpdate()
        {
            _rejectedOverlay.IsHeld = _key.action.IsPressed();
        }

        private void OnDisable()
        {
            _inventory.InventoryChanged -= OnInventoryChanged;
            _inventory.SupplyRejected -= OnSupplyRejected;
        }

        private void OnInventoryChanged()
        {
            _count.text = _inventory.CountOf(_supply).ToString();
        }

        // Every slot hears every rejected supply -> only the slot of that supply turns red
        private void OnSupplyRejected(SupplyType supply)
        {
            if (supply == _supply)
            {
                _rejectedOverlay.Show();
            }
        }
    }
}
