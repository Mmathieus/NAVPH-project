using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows one offered contract in the contract panel, highlighted when it can be completed</summary>
    public class ContractSlot : MonoBehaviour
    {
        [Tooltip("Turns to the highlight color when the contract can be completed")]
        [SerializeField] private Image _background;
        [Tooltip("Resource of each item on its own line, the main item bold")]
        [SerializeField] private TMP_Text _resources;
        [Tooltip("Pieces in the warehouse and pieces needed on each line, for example 4/10")]
        [SerializeField] private TMP_Text _counts;
        [Tooltip("Accent of the GDD sketches, the final look comes with the interface elements")]
        [SerializeField] private Color _completableColor = new Color32(0x8B, 0x45, 0x13, 0xFF);

        // The background as set in the scene, a contract that cannot be completed keeps it
        private Color _color;

        private void Awake()
        {
            _color = _background.color;
        }

        public void Show(Contract contract, Warehouse warehouse, bool canComplete)
        {
            gameObject.SetActive(true);
            var resources = new string[contract.Items.Count];
            var counts = new string[contract.Items.Count];
            for (int i = 0; i < contract.Items.Count; i++)
            {
                ContractItem item = contract.Items[i];
                // The main item names the contract -> bold as in the sketches of GDD chapter 7
                resources[i] = i == 0 ? $"<b>{item.Resource.DisplayName}</b>" : item.Resource.DisplayName;
                counts[i] = $"{warehouse.CountOf(item.Resource)}/{item.Count}";
            }
            _resources.text = string.Join("\n", resources);
            _counts.text = string.Join("\n", counts);
            _background.color = canComplete ? _completableColor : _color;
        }

        public void Hide()
        {
            gameObject.SetActive(false);
        }
    }
}
