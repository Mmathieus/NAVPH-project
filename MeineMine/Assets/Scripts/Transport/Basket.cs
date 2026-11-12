using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the dug pieces by block type, spoil and resources alike, up to its capacity</summary>
    public class Basket : MonoBehaviour
    {
        [Tooltip("Pieces, the starting basket from GDD 3.3")]
        [SerializeField] private int _capacity = 20;

        private readonly Dictionary<BlockType, int> _pieces = new Dictionary<BlockType, int>();
        private int _count;

        public int Count => _count;
        public int Capacity => _capacity;
        public bool IsFull => _count >= _capacity;
        public event Action BasketChanged;

        /// <summary>One dug block is one piece, the caller checks IsFull first</summary>
        public void Add(BlockType block)
        {
            _pieces[block] = _pieces.GetValueOrDefault(block) + 1;
            _count++;
            BasketChanged?.Invoke();
        }
    }
}
