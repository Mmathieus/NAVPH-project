using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Shows one offered contract in the contract panel, highlighted when it can be completed</summary>
    public class ContractSlot : MonoBehaviour
    {
        [Tooltip("Recess of the slot, highlighted when the contract can be completed")]
        [SerializeField] private Image _background;
        [Tooltip("A contract that cannot be completed, Recess_0 in the HUD and Recess_2 with a brown ring on the board")]
        [SerializeField] private Sprite _recess;
        [Tooltip("Recess_1 with a ring in the yellow of the lamp, a contract that can be completed")]
        [SerializeField] private Sprite _completableRecess;
        [Tooltip("Resource of each item on its own line, the items after the main one in the item color")]
        [SerializeField] private TMP_Text _resources;
        [Tooltip("Pieces in the warehouse and pieces needed on each line, for example 4/10")]
        [SerializeField] private TMP_Text _counts;
        [Tooltip("Items after the main one, the resource and its pieces, the main item keeps the color of the text")]
        [SerializeField] private Color _itemColor = new Color32(0xA0, 0x98, 0x8C, 0xFF);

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
            // Both recesses come from the Inspector: the board draws its rows on opening, which can come before their Awake
            _background.sprite = canComplete ? _completableRecess : _recess;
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
