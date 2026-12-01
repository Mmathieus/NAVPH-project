using System;
using System.Collections;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Ends the game: a victory after the last contract, a defeat in place of a rescue or after a collapse that loses it</summary>
    public class GameSession : MonoBehaviour
    {
        [SerializeField] private ContractBoard _board;
        [SerializeField] private Rescue _rescue;
        [SerializeField] private Ceiling _ceiling;
        [SerializeField] private World _world;
        [SerializeField] private Warehouse _warehouse;
        [SerializeField] private Carriers _carriers;
        [SerializeField] private Basket _basket;
        [Tooltip("Lost in a collapse and with the basket in a rescue, the world never adds more (game.md §8)")]
        [SerializeField] private BlockType _diamond;
        [Tooltip("Seconds the game runs on after a collapse that ends it, game.md §9")]
        [SerializeField] private float _collapseEndDelay = 1f;

        private bool _hasEnded;
        private EndCause _cause;

        /// <summary>Read by the end screen once the game has ended</summary>
        public EndCause Cause => _cause;
        /// <summary>
        /// No money for the rescue and no free rescue left, or the basket holds diamonds the contracts left need.
        /// A rescue loses the basket of the miner -> only the diamonds outside it count.
        /// </summary>
        public bool RescueEndsGame => _rescue.IsFatal || DiamondsOutsideBasket() < _board.NeededCountOf(_diamond);
        public event Action GameEnded;

        private void OnEnable()
        {
            _board.ContractCompleted += OnContractCompleted;
            _ceiling.CeilingCollapsed += OnCeilingCollapsed;
        }

        private void OnDisable()
        {
            _board.ContractCompleted -= OnContractCompleted;
            _ceiling.CeilingCollapsed -= OnCeilingCollapsed;
        }

        /// <summary>Ends the game in place of a rescue, the caller checks RescueEndsGame first</summary>
        public void EndByRescue()
        {
            // Death comes before the basket is lost -> it is the cause when both would end the game (game.md §9)
            End(_rescue.IsFatal ? EndCause.NoMoney : EndCause.NoDiamonds);
        }

        // The order of handing in is up to the player -> the last one completed wins, whichever it is (game.md §2)
        private void OnContractCompleted()
        {
            if (_board.CompletedCount == _board.ContractCount)
            {
                End(EndCause.AllContracts);
            }
        }

        // The basket of the miner counts too -> a miner with diamonds in it does not lose by a collapse (game.md §3)
        private void OnCeilingCollapsed(CrackingGroup group)
        {
            if (DiamondsOutsideBasket() + _basket.CountOf(_diamond) < _board.NeededCountOf(_diamond))
            {
                StartCoroutine(EndAfterCollapse());
            }
        }

        // The player sees what lost the game, then it stops (game.md §9).
        // On scaled time -> a screen opened meanwhile holds it back.
        private IEnumerator EndAfterCollapse()
        {
            yield return new WaitForSeconds(_collapseEndDelay);
            // Another collapse in the same frame or a rescue meanwhile may have ended the game already
            if (!_hasEnded)
            {
                End(EndCause.NoDiamonds);
            }
        }

        // The world, the warehouse and the carriers on the way to it
        private int DiamondsOutsideBasket()
        {
            return _world.CountOf(_diamond) + _warehouse.CountOf(_diamond) + _carriers.CountOf(_diamond);
        }

        private void End(EndCause cause)
        {
            _hasEnded = true;
            _cause = cause;
            GameEnded?.Invoke();
        }
    }
}
