using TMPro;
using UnityEngine;

namespace MeineMine
{
    /// <summary>A statistic on the end screen: the label on the left, the value on the right, dots lead from one to the other</summary>
    public class StatisticRow : MonoBehaviour
    {
        // Between the dots and the texts in px of the game picture, as end_content in art/screens.py
        private const int LeaderGap = 3;

        [Tooltip("Fills the row, aligned to the left")]
        [SerializeField] private TMP_Text _label;
        [Tooltip("Fills the row, aligned to the right")]
        [SerializeField] private TMP_Text _value;
        [Tooltip("Leader in Tiled mode, the code sets where it starts and how wide it is")]
        [SerializeField] private RectTransform _leader;

        /// <summary>Writes the value and lays the dots from the label to it, the row must be active</summary>
        public void Show(string value)
        {
            _value.text = value;
            // Lays out the texts now, not only before drawing -> they can be measured
            _label.ForceMeshUpdate();
            _value.ForceMeshUpdate();
            int left = RightEdgeOf(_label) + LeaderGap;
            int right = LeftEdgeOf(_value) - LeaderGap;
            _leader.anchoredPosition = new Vector2(left, _leader.anchoredPosition.y);
            _leader.sizeDelta = new Vector2(right - left, _leader.sizeDelta.y);
        }

        // The pen before the first character from the left edge of the row, the texts fill the row.
        // The coin of the money is a character too -> the dots end before it.
        private static int LeftEdgeOf(TMP_Text text)
        {
            TMP_TextInfo info = text.textInfo;
            return Mathf.RoundToInt(info.characterInfo[info.lineInfo[0].firstVisibleCharacterIndex].origin - text.rectTransform.rect.xMin);
        }

        // The pen after the last character from the left edge of the row
        private static int RightEdgeOf(TMP_Text text)
        {
            TMP_TextInfo info = text.textInfo;
            return Mathf.RoundToInt(info.characterInfo[info.lineInfo[0].lastVisibleCharacterIndex].xAdvance - text.rectTransform.rect.xMin);
        }
    }
}
