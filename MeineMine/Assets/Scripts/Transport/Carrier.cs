using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>One carrier on his trip, the basket he carries to the warehouse and when he gets there and back to the miner</summary>
    public class Carrier
    {
        // Pieces by block type from the swap until he unloads them in the warehouse, then null
        private Dictionary<BlockType, int> _pieces;
        private float _arrivalTime;
        private float _returnTime;
        // Every carrier starts with the miner
        private bool _isIdle = true;

        /// <summary>Waits with the miner and takes a full basket right away</summary>
        public bool IsIdle => _isIdle;
        /// <summary>Carries a basket and has reached the warehouse with it</summary>
        public bool HasArrived => _pieces != null && Time.time >= _arrivalTime;
        /// <summary>Back with the miner, only once he unloaded the basket in the warehouse</summary>
        public bool HasReturned => !_isIdle && _pieces == null && Time.time >= _returnTime;
        /// <summary>When he reaches the warehouse, in Time.time</summary>
        public float ArrivalTime => _arrivalTime;
        /// <summary>When he is back with the miner, in Time.time</summary>
        public float ReturnTime => _returnTime;

        /// <summary>Pieces of the block type he carries, 0 without a basket</summary>
        public int CountOf(BlockType block)
        {
            return _pieces == null ? 0 : _pieces.GetValueOrDefault(block);
        }

        /// <summary>Takes the pieces of the miner on a trip, routeTime in seconds one way, the time of the trip stays fixed</summary>
        public void Leave(Dictionary<BlockType, int> pieces, float routeTime, float stopTime)
        {
            _pieces = pieces;
            _arrivalTime = Time.time + routeTime;
            _returnTime = _arrivalTime + stopTime + routeTime;
            _isIdle = false;
        }

        /// <summary>Hands over the pieces in the warehouse, the caller checks HasArrived first</summary>
        public Dictionary<BlockType, int> Unload()
        {
            Dictionary<BlockType, int> pieces = _pieces;
            _pieces = null;
            return pieces;
        }

        /// <summary>Waits with the miner again, the caller checks HasReturned first</summary>
        public void Return()
        {
            _isIdle = true;
        }
    }
}
