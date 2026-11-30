using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Rescues the miner: takes the price and the basket, heals and wakes the miner at the warehouse</summary>
    public class Rescue : MonoBehaviour
    {
        [SerializeField] private Health _health;
        [SerializeField] private Wallet _wallet;
        [SerializeField] private Basket _basket;
        [SerializeField] private MinerMovement _movement;
        [Tooltip("Buildings/Warehouse, the miner wakes up in front of its door in the middle")]
        [SerializeField] private Building _warehouse;
        [Tooltip("Fixed part of the price, GDD 5.5")]
        [SerializeField] private int _basePrice = 50;
        [Tooltip("Price for each block of depth, GDD 5.5")]
        [SerializeField] private int _pricePerBlock = 2;
        [Tooltip("Free rescues for the whole game, GDD 5.5")]
        [SerializeField] private int _freeRescueCount = 3;
        [Tooltip("Points, a rescue heals at least up to this, GDD 5.5")]
        [SerializeField] private int _minHealth = 50;

        private int _freeRescues;

        public int FreeRescues => _freeRescues;
        /// <summary>The deeper the miner, the higher, depth as in the HUD</summary>
        public int Price => _basePrice + _pricePerBlock * _movement.Depth;
        /// <summary>Without the money for the price a free rescue pays the rest</summary>
        public bool NeedsFreeRescue => !_wallet.CanPay(Price);
        /// <summary>
        /// The money a rescue takes now, the price or all the money when a free rescue pays the rest.
        /// All -> a player just under the price never ends better than one just over it (game.md §3).
        /// </summary>
        public int Payment => NeedsFreeRescue ? _wallet.Money : Price;
        /// <summary>No money for the price and no free rescue left -> the miner dies</summary>
        public bool IsFatal => NeedsFreeRescue && _freeRescues == 0;
        /// <summary>From the pause only under the surface: nothing to rescue from up there and a misclick would cost the price</summary>
        public bool CanBeCalled => _movement.Depth > 0;
        /// <summary>The money paid, whether a free rescue paid the rest, the pieces lost from the basket by block type</summary>
        public event Action<int, bool, Dictionary<BlockType, int>> Rescued;
        /// <summary>No money for the rescue and no free rescue left</summary>
        public event Action MinerDied;

        private void Awake()
        {
            _freeRescues = _freeRescueCount;
        }

        /// <summary>After an accident or from the pause, Screens calls it in the dark of the blackout</summary>
        public void RescueMiner()
        {
            if (IsFatal)
            {
                MinerDied?.Invoke();
                return;
            }
            // Before the miner wakes up on the surface, the payment counts the depth of the accident
            int paid = Payment;
            bool spentFreeRescue = NeedsFreeRescue;
            if (spentFreeRescue)
            {
                _freeRescues--;
            }
            _wallet.Pay(paid);
            // Only the basket of the miner is lost, the baskets of the carriers still reach the warehouse (game.md §5)
            Dictionary<BlockType, int> lostPieces = _basket.TakeAll();
            // A rescue from the pause with more health keeps it
            if (_health.Points < _minHealth)
            {
                _health.Heal(_minHealth - _health.Points);
            }
            _movement.WakeUp(_warehouse.FrontCell);
            Rescued?.Invoke(paid, spentFreeRescue, lostPieces);
        }
    }
}
