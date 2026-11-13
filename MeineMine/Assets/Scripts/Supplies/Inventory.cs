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

        /// <summary>Takes one piece, the caller checks Has first</summary>
        public void Take(SupplyType supply)
        {
            _counts[supply]--;
            InventoryChanged?.Invoke();
        }
    }
}
