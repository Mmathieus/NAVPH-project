using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Draws a bar of the HUD, a fill over its background with a value, red as a warning or for a rejected action</summary>
    public class Bar : MonoBehaviour
    {
        [Tooltip("Turns red for a moment when an action with the bar is rejected")]
        [SerializeField] private Image _background;
        [Tooltip("Stretched over the bar background, its right edge follows the share")]
        [SerializeField] private Image _fill;
        [Tooltip("The value of the bar, for example 7/20 or 80")]
        [SerializeField] private TMP_Text _valueText;
        [SerializeField] private Color _color = Color.white;
        [Tooltip("Warning from the palette in GDD chapter 8")]
        [SerializeField] private Color _warningColor = new Color32(0xE8, 0x32, 0x3C, 0xFF);
        [Tooltip("Seconds the background stays red after a rejected action")]
        [SerializeField] private float _rejectedTime = 0.2f;

        // The background as set in the scene, it turns back to it from red
        private Color _backgroundColor;
        // Seconds left until the background turns back from red
        private float _rejectedTimeLeft;

        private void Start()
        {
            _backgroundColor = _background.color;
        }

        private void LateUpdate()
        {
            _rejectedTimeLeft -= Time.deltaTime;
            _background.color = _rejectedTimeLeft > 0f ? _warningColor : _backgroundColor;
        }

        /// <summary>Share of the full bar from 0 to 1</summary>
        public void Show(float share, string value, bool isWarning)
        {
            // Anchors run from 0 to 1 across the background -> the right one sits at the share
            _fill.rectTransform.anchorMax = new Vector2(share, 1f);
            _fill.color = isWarning ? _warningColor : _color;
            _valueText.text = value;
        }

        /// <summary>Turns the background red for a moment, the fill of an empty bar would not show it</summary>
        public void ShowRejected()
        {
            _rejectedTimeLeft = _rejectedTime;
        }
    }
}
