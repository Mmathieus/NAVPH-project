using UnityEngine;

namespace MeineMine
{
    /// <summary>Shows the offered contracts in the HUD with the pieces in the warehouse</summary>
    public class ContractPanel : MonoBehaviour
    {
        [SerializeField] private ContractBoard _board;
        [SerializeField] private Warehouse _warehouse;
        [Tooltip("One slot per offered contract, from the top")]
        [SerializeField] private ContractSlot[] _slots;

        private void OnEnable()
        {
            _warehouse.BasketUnloaded += OnBasketUnloaded;
            _board.ContractCompleted += OnContractCompleted;
        }

        // The board and the warehouse announce only a change -> the panel draws the first offers itself
        private void Start()
        {
            Draw();
        }

        private void OnDisable()
        {
            _warehouse.BasketUnloaded -= OnBasketUnloaded;
            _board.ContractCompleted -= OnContractCompleted;
        }

        private void OnBasketUnloaded()
        {
            Draw();
        }

        private void OnContractCompleted()
        {
            Draw();
        }

        // Only the warehouse counts, not the basket -> the panel shows the same numbers as the board (game.md §9)
        private void Draw()
        {
            for (int i = 0; i < _slots.Length; i++)
            {
                // At the end of the game fewer contracts are left than slots
                if (i < _board.Offers.Count)
                {
                    _slots[i].Show(_board.Offers[i], _warehouse, _board.CanComplete(_board.Offers[i]));
                }
                else
                {
                    _slots[i].Hide();
                }
            }
        }
    }
}
