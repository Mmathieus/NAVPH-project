using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the pieces of each supply the miner carries</summary>
    public class Inventory : MonoBehaviour
    {
        [Tooltip("Every supply of the game, each starts with its StartCount")]
        [SerializeField] private SupplyType[] _supplies;

        private readonly Dictionary<SupplyType, int> _counts = new Dictionary<SupplyType, int>();

        public event Action InventoryChanged;
        /// <summary>An action with the supply was rejected, the HUD shows it on the slot of the supply instead of the cursor</summary>
        public event Action<SupplyType> SupplyRejected;

        private void Awake()
        {
            foreach (SupplyType supply in _supplies)
            {
                _counts[supply] = supply.StartCount;
            }
        }

        public int CountOf(SupplyType supply)
        {
            return _counts[supply];
        }

        public bool Has(SupplyType supply)
        {
            return _counts[supply] > 0;
        }

        /// <summary>The supply has its limit of pieces, the shop sells no more</summary>
        public bool IsAtLimit(SupplyType supply)
        {
            return _counts[supply] >= supply.Limit;
        }

        /// <summary>Takes one piece, the caller checks Has first</summary>
        public void Take(SupplyType supply)
        {
            _counts[supply]--;
            InventoryChanged?.Invoke();
        }

        /// <summary>Adds one bought piece, the caller checks IsAtLimit first</summary>
        public void Add(SupplyType supply)
        {
            _counts[supply]++;
            InventoryChanged?.Invoke();
        }

        /// <summary>Announces SupplyRejected, called by whoever rejects an action with the supply</summary>
        public void Reject(SupplyType supply)
        {
            SupplyRejected?.Invoke(supply);
        }
    }
}
