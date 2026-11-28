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
        [Tooltip("Resource of each item on its own line, the items after the main one in the item color")]
        [SerializeField] private TMP_Text _resources;
        [Tooltip("Pieces in the warehouse and pieces needed on each line, for example 4/10")]
        [SerializeField] private TMP_Text _counts;
        [Tooltip("Accent of the GDD sketches, the final look comes with the interface elements")]
        [SerializeField] private Color _completableColor = new Color32(0x8B, 0x45, 0x13, 0xFF);
        [Tooltip("Items after the main one, the resource and its pieces, the main item keeps the color of the text")]
        [SerializeField] private Color _itemColor = new Color32(0xA0, 0x98, 0x8C, 0xFF);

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
                // The main item names the contract -> the others are dimmer, bold would blur the letters of the pixel font
                resources[i] = i == 0 ? item.Resource.DisplayName : Dimmed(item.Resource.DisplayName);
                string count = $"{warehouse.CountOf(item.Resource)}/{item.Count}";
                counts[i] = i == 0 ? count : Dimmed(count);
            }
            _resources.text = string.Join("\n", resources);
            _counts.text = string.Join("\n", counts);
            _background.color = canComplete ? _completableColor : _color;
        }

        public void Hide()
        {
            gameObject.SetActive(false);
        }

        // The items after the main one in the item color, the resource and its pieces alike
        private string Dimmed(string text)
        {
            return $"<color=#{ColorUtility.ToHtmlStringRGB(_itemColor)}>{text}</color>";
        }
    }
}
