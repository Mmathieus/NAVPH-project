using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows in the window what a rescue took: the price, the pieces lost from the basket and the free rescues left</summary>
    public class AccidentSummary : MonoBehaviour
    {
        // Joins a name with its count -> TextMeshPro never wraps a line between them (game.md §9)
        private const char NoBreakSpace = ' ';
        // The coin of the HUD from CoinIconText, the sprite asset of the text of the window
        private const string Coin = "<sprite name=\"CoinIcon_0\">";

        [SerializeField] private Rescue _rescue;
        [SerializeField] private Dialog _dialog;
        [Tooltip("Label of the price line, the price follows it")]
        [SerializeField] private string _priceLabel;
        [Tooltip("After the price, when a free rescue paid the rest")]
        [SerializeField] private string _freeRescueSuffix;
        [Tooltip("Label of the line of the lost pieces")]
        [SerializeField] private string _lostLabel;
        [Tooltip("After the label of the lost pieces when the basket was empty")]
        [SerializeField] private string _nothingLost;
        [Tooltip("All the spoil as one piece, spoil blocks have no name of their own")]
        [SerializeField] private string _spoilName;
        [Tooltip("Label of the line of the free rescues left")]
        [SerializeField] private string _freeRescuesLabel;

        private void OnEnable()
        {
            _rescue.Rescued += OnRescued;
        }

        private void OnDisable()
        {
            _rescue.Rescued -= OnRescued;
        }

        // Rescued comes in the dark of the blackout -> the window shows up with the miner waking up
        private void OnRescued(int paid, bool spentFreeRescue, Dictionary<BlockType, int> lostPieces)
        {
            string price = spentFreeRescue ? $"{paid} {_freeRescueSuffix}" : $"{paid}";
            _dialog.ShowSummary(
                $"{_priceLabel} {Coin}{price}\n{_lostLabel} {Lost(lostPieces)}\n{_freeRescuesLabel} {_rescue.FreeRescues}"
            );
        }

        // Names with counts from the most valuable resource, the spoil last as one (game.md §9)
        private string Lost(Dictionary<BlockType, int> pieces)
        {
            if (pieces.Count == 0)
            {
                return _nothingLost;
            }
            var resources = new List<BlockType>();
            int spoil = 0;
            foreach (KeyValuePair<BlockType, int> piece in pieces)
            {
                if (piece.Key.IsSpoil)
                {
                    spoil += piece.Value;
                }
                else
                {
                    resources.Add(piece.Key);
                }
            }
            resources.Sort((first, second) => second.Value.CompareTo(first.Value));
            var names = new List<string>();
            foreach (BlockType resource in resources)
            {
                names.Add($"{resource.DisplayName}{NoBreakSpace}{pieces[resource]}");
            }
            if (spoil > 0)
            {
                names.Add($"{_spoilName}{NoBreakSpace}{spoil}");
            }
            return string.Join(", ", names);
        }
    }
}
