using System;
using System.Collections.Generic;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Holds the dug pieces by block type, spoil and resources alike, up to its capacity</summary>
    public class Basket : MonoBehaviour
    {
        [SerializeField] private Upgrades _upgrades;
        [Tooltip("The basket upgrade, its owned tier sets the capacity")]
        [SerializeField] private UpgradeType _upgrade;

        private readonly Dictionary<BlockType, int> _pieces = new Dictionary<BlockType, int>();
        private int _count;

        public int Count => _count;
        /// <summary>Pieces, the value of the owned tier is whole</summary>
        public int Capacity => Mathf.RoundToInt(_upgrades.ValueOf(_upgrade));
        public bool IsFull => _count >= Capacity;
        public bool IsEmpty => _count == 0;
        public event Action BasketChanged;
        /// <summary>An action with the basket was rejected, the HUD shows it on the basket bar</summary>
        public event Action BasketRejected;

        private void OnEnable()
        {
            _upgrades.UpgradeBought += OnUpgradeBought;
        }

        private void OnDisable()
        {
            _upgrades.UpgradeBought -= OnUpgradeBought;
        }

        public int CountOf(BlockType block)
        {
            return _pieces.GetValueOrDefault(block);
        }

        /// <summary>One dug block is one piece, the caller checks IsFull first</summary>
        public void Add(BlockType block)
        {
            _pieces[block] = _pieces.GetValueOrDefault(block) + 1;
            _count++;
            BasketChanged?.Invoke();
        }

        /// <summary>Empties the basket and hands over its pieces by block type</summary>
        public Dictionary<BlockType, int> TakeAll()
        {
            // A copy, the basket clears its own pieces right after
            var pieces = new Dictionary<BlockType, int>(_pieces);
            _pieces.Clear();
            _count = 0;
            BasketChanged?.Invoke();
            return pieces;
        }

        /// <summary>Announces BasketRejected, called by whoever rejects an action with the basket</summary>
        public void Reject()
        {
            BasketRejected?.Invoke();
        }

        // A bigger capacity changes the basket too -> the bar redraws and a full basket takes pieces again
        private void OnUpgradeBought(UpgradeType upgrade)
        {
            if (upgrade == _upgrade)
            {
                BasketChanged?.Invoke();
            }
        }
    }
}
