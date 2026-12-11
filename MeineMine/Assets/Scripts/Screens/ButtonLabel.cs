using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Colors the label of a button by the state whose sprite the button shows</summary>
    [RequireComponent(typeof(Button))]
    public class ButtonLabel : MonoBehaviour
    {
        [Tooltip("Text of the button, its child")]
        [SerializeField] private TMP_Text _label;
        [Tooltip("Letters at rest, BUTTON_INKS in art/ui.py")]
        [SerializeField] private Color _normalColor = new Color32(0xF3, 0xC0, 0x2D, 0xFF);
        [Tooltip("Letters under the mouse, lit up like the face")]
        [SerializeField] private Color _hoverColor = new Color32(0xFB, 0xD5, 0x63, 0xFF);
        [Tooltip("Letters while the mouse button is down")]
        [SerializeField] private Color _pressedColor = new Color32(0xF3, 0xC0, 0x2D, 0xFF);
        [Tooltip("Letters of a button that cannot be clicked, in dull brass")]
        [SerializeField] private Color _disabledColor = new Color32(0x79, 0x6D, 0x4B, 0xFF);

        private Button _button;

        private void Awake()
        {
            _button = GetComponent<Button>();
        }

        // The EventSystem changes the state in its Update -> the label follows after it in the same frame
        private void LateUpdate()
        {
            _label.color = ColorOf(_button.image.overrideSprite);
        }

        // Sprite Swap lays the sprite of the state over the image, at rest the image shows its own sprite
        private Color ColorOf(Sprite shown)
        {
            SpriteState states = _button.spriteState;
            if (shown == states.disabledSprite)
            {
                return _disabledColor;
            }
            if (shown == states.pressedSprite)
            {
                return _pressedColor;
            }
            return shown == states.highlightedSprite ? _hoverColor : _normalColor;
        }
    }
}
