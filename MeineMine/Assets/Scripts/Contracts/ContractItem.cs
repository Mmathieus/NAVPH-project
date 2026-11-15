using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>One item of a contract, pieces of one resource the warehouse must hold</summary>
    [Serializable]
    public struct ContractItem
    {
        [SerializeField] private BlockType _resource;
        [Tooltip("Pieces, from the contract table in GDD chapter 5")]
        [SerializeField] private int _count;

        public BlockType Resource => _resource;
        public int Count => _count;
    }
}
