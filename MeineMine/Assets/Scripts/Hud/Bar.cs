using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Draws a bar of the HUD, a fill over its background with a value, red as a warning</summary>
    public class Bar : MonoBehaviour
    {
        [Tooltip("Stretched over the bar background, its right edge follows the share")]
        [SerializeField] private Image _fill;
        [Tooltip("The value of the bar, for example 7/20 or 80")]
        [SerializeField] private TMP_Text _valueText;
        [Tooltip("Fill without a warning, the color of the HUD text")]
        [SerializeField] private Color _color = new Color32(0xDC, 0xD6, 0xCC, 0xFF);
        [Tooltip("Warning from the palette in GDD chapter 8")]
        [SerializeField] private Color _warningColor = new Color32(0xE8, 0x32, 0x3C, 0xFF);

        /// <summary>Share of the full bar from 0 to 1</summary>
        public void Show(float share, string value, bool isWarning)
        {
            // Anchors run from 0 to 1 across the background -> the right one sits at the share
            _fill.rectTransform.anchorMax = new Vector2(share, 1f);
            _fill.color = isWarning ? _warningColor : _color;
            _valueText.text = value;
        }
    }
}
