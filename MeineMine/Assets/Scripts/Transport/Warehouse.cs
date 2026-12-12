using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the resources in the warehouse and the spoil on the spoil heap, both from unloaded baskets</summary>
    public class Warehouse : MonoBehaviour
    {
        [SerializeField] private Basket _basket;

        private readonly Dictionary<BlockType, int> _resources = new Dictionary<BlockType, int>();
        private int _spoilCount;

        public int SpoilCount => _spoilCount;
        public event Action BasketUnloaded;
        /// <summary>The miner unloaded the basket, BasketUnloaded comes for a carrier too</summary>
        public event Action MinerUnloaded;

        public int CountOf(BlockType resource)
        {
            return _resources.GetValueOrDefault(resource);
        }

        /// <summary>Takes pieces of a resource for a contract, the caller checks CountOf first</summary>
        public void Take(BlockType resource, int count)
        {
            _resources[resource] -= count;
        }

        /// <summary>Unloads the basket of the miner, rejected when it is empty</summary>
        public void UnloadBasket()
        {
            if (_basket.IsEmpty)
            {
                _basket.Reject();
                return;
            }
            Unload(_basket.TakeAll());
            MinerUnloaded?.Invoke();
        }

        /// <summary>Unloads the pieces of a basket by block type, of the miner or of a carrier</summary>
        public void Unload(Dictionary<BlockType, int> pieces)
        {
            // Spoil goes to the spoil heap, every other block to the warehouse
            foreach (KeyValuePair<BlockType, int> piece in pieces)
            {
                if (piece.Key.IsSpoil)
                {
                    _spoilCount += piece.Value;
                }
                else
                {
                    _resources[piece.Key] = _resources.GetValueOrDefault(piece.Key) + piece.Value;
                }
            }
            BasketUnloaded?.Invoke();
        }
    }
}
