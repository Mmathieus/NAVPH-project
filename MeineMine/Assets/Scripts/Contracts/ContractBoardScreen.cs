using TMPro;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the offered contracts on the board screen and how many of all contracts are completed</summary>
    public class ContractBoardScreen : MonoBehaviour
    {
        [SerializeField] private ContractBoard _board;
        [Tooltip("One row per offered contract, from the top")]
        [SerializeField] private ContractRow[] _rows;
        [Tooltip("Completed contracts out of all, for example 8/11")]
        [SerializeField] private TMP_Text _completed;

        // The screen is off in the scene and turns on only when it opens -> it draws the board as it is at that moment
        private void OnEnable()
        {
            _board.ContractCompleted += OnContractCompleted;
            OnContractCompleted();
        }

        private void OnDisable()
        {
            _board.ContractCompleted -= OnContractCompleted;
        }

        private void OnContractCompleted()
        {
            for (int i = 0; i < _rows.Length; i++)
            {
                // At the end of the game fewer contracts are left than rows
                if (i < _board.Offers.Count)
                {
                    _rows[i].Show(_board.Offers[i]);
                }
                else
                {
                    _rows[i].Hide();
                }
            }
            _completed.text = $"{_board.CompletedCount}/{_board.ContractCount}";
        }
    }
}
