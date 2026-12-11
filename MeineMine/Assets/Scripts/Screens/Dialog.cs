using System;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

namespace MeineMine
{
    /// <summary>Window over the game that fits its text: a tip, the accident summary or a question</summary>
    public class Dialog : MonoBehaviour
    {
        // Paper around the text and the buttons in px of the game picture, as dialog_window in art/screens.py
        private const int Margin = 6;
        private const int TextTop = 4;
        // Lines of VT323 12.5 with Line Spacing -12, a line with the coin is 2 px taller
        private const int LineHeight = 11;
        // From the box of the last line to the buttons
        private const int ButtonsGap = 7;

        [Tooltip("ScreenFrame in Tiled mode, the code sets its size")]
        [SerializeField] private Image _window;
        [Tooltip("As wide as the longest line may be, a longer line wraps")]
        [SerializeField] private TMP_Text _text;
        [Tooltip("Row at the bottom of the window, the code moves it to the middle")]
        [SerializeField] private HorizontalLayoutGroup _buttons;
        [SerializeField] private Button _okButton;
        [SerializeField] private Button _disableTipsButton;
        [SerializeField] private Button _yesButton;
        [SerializeField] private Button _noButton;

        // What Áno does in the open question
        private Action _onYes;

        public bool IsOpen => gameObject.activeSelf;

        public event Action Opened;
        public event Action Closed;
        public event Action TipsDisabled;

        private void OnEnable()
        {
            _okButton.onClick.AddListener(Close);
            _disableTipsButton.onClick.AddListener(OnDisableTipsClicked);
            _yesButton.onClick.AddListener(OnYesClicked);
            _noButton.onClick.AddListener(Close);
        }

        private void OnDisable()
        {
            _okButton.onClick.RemoveListener(Close);
            _disableTipsButton.onClick.RemoveListener(OnDisableTipsClicked);
            _yesButton.onClick.RemoveListener(OnYesClicked);
            _noButton.onClick.RemoveListener(Close);
        }

        public void ShowTip(string tip)
        {
            Show(tip, _okButton, _disableTipsButton);
        }

        public void ShowSummary(string summary)
        {
            Show(summary, _okButton);
        }

        public void Ask(string question, Action onYes)
        {
            _onYes = onYes;
            Show(question, _yesButton, _noButton);
        }

        /// <summary>OK, Nie and Esc do nothing more than this</summary>
        public void Close()
        {
            gameObject.SetActive(false);
            Closed?.Invoke();
        }

        // Closed first -> whatever Áno opens stays open
        private void OnYesClicked()
        {
            Close();
            _onYes();
        }

        private void OnDisableTipsClicked()
        {
            Close();
            TipsDisabled?.Invoke();
        }

        // A sentence on a line in the middle, the buttons in the middle under the text, OK or Áno first
        private void Show(string text, params Button[] buttons)
        {
            gameObject.SetActive(true);
            // Layout Group skips the hidden buttons
            foreach (Transform button in _buttons.transform)
            {
                button.gameObject.SetActive(false);
            }
            foreach (Button button in buttons)
            {
                button.gameObject.SetActive(true);
            }
            _text.text = text;
            // Lays out the lines now, not only before drawing -> they can be measured
            _text.ForceMeshUpdate();
            TMP_TextInfo lines = _text.textInfo;
            Vector2 buttonSize = buttons[0].image.rectTransform.rect.size;
            int buttonsWidth = Mathf.RoundToInt(buttons.Length * buttonSize.x + (buttons.Length - 1) * _buttons.spacing);
            int paperWidth = Mathf.Max(LongestLine(lines), buttonsWidth) + 2 * Margin;
            // From the baseline of the first line to the last one -> a taller line with the coin pushes the lines under it
            int textHeight = Mathf.RoundToInt(lines.lineInfo[0].baseline - lines.lineInfo[lines.lineCount - 1].baseline) + LineHeight;
            int paperHeight = TextTop + textHeight + ButtonsGap + Mathf.RoundToInt(buttonSize.y) + Margin;
            // Border of the sprite: left, bottom, right and top beam up to the paper
            Vector4 border = _window.sprite.border;
            int width = paperWidth + Mathf.RoundToInt(border.x + border.z);
            int height = paperHeight + Mathf.RoundToInt(border.y + border.w);
            _window.rectTransform.sizeDelta = new Vector2(width, height);
            // Pivot in the top left corner keeps it on a whole pixel, the middle of an odd size would be on half a pixel
            _window.rectTransform.anchoredPosition = new Vector2(-(width + 1) / 2, (height + 1) / 2);
            var row = (RectTransform)_buttons.transform;
            row.anchoredPosition = new Vector2(border.x + (paperWidth - buttonsWidth) / 2, row.anchoredPosition.y);
            Opened?.Invoke();
        }

        // Width of the longest line as TextMeshPro wrapped it: from the pen before its first letter to the pen after its last
        private static int LongestLine(TMP_TextInfo lines)
        {
            int longest = 0;
            for (int i = 0; i < lines.lineCount; i++)
            {
                TMP_LineInfo line = lines.lineInfo[i];
                float width = lines.characterInfo[line.lastVisibleCharacterIndex].xAdvance
                    - lines.characterInfo[line.firstVisibleCharacterIndex].origin;
                longest = Mathf.Max(longest, Mathf.RoundToInt(width));
            }
            return longest;
        }
    }
}
