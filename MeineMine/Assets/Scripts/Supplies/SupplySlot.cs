using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows the pieces of one supply in the inventory, red for a moment when an action with it is rejected</summary>
    public class SupplySlot : MonoBehaviour
    {
        [SerializeField] private Inventory _inventory;
        [SerializeField] private MinerPlacing _placing;
        [SerializeField] private SupplyType _supply;
        [Tooltip("Pieces in the inventory, for example 14")]
        [SerializeField] private TMP_Text _count;
        [Tooltip("Turns red for a moment when an action with the supply is rejected")]
        [SerializeField] private Image _background;
        [Tooltip("Warning from the palette in GDD chapter 8")]
        [SerializeField] private Color _rejectedColor = new Color32(0xE8, 0x32, 0x3C, 0xFF);
        [Tooltip("Seconds the background stays red after a rejected action")]
        [SerializeField] private float _rejectedTime = 0.2f;

        // The background as set in the scene, it turns back to it from red
        private Color _color;
        // Seconds left until the background turns back from red
        private float _rejectedTimeLeft;

        private void OnEnable()
        {
            _inventory.InventoryChanged += OnInventoryChanged;
            _placing.SupplyRejected += OnSupplyRejected;
        }

        // The inventory announces only a change -> the slot draws the starting pieces itself
        private void Start()
        {
            _color = _background.color;
            OnInventoryChanged();
        }

        private void LateUpdate()
        {
            _rejectedTimeLeft -= Time.deltaTime;
            _background.color = _rejectedTimeLeft > 0f ? _rejectedColor : _color;
        }

        private void OnDisable()
        {
            _inventory.InventoryChanged -= OnInventoryChanged;
            _placing.SupplyRejected -= OnSupplyRejected;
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
                _rejectedTimeLeft = _rejectedTime;
            }
        }
    }
}
