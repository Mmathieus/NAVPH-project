using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Depth range in which one ore lies in the rock</summary>
    [Serializable]
    public struct OreRange
    {
        [SerializeField] private BlockType _ore;
        [Tooltip("Blocks from the surface, the first depth with the ore")]
        [SerializeField] private int _topDepth;
        [Tooltip("Blocks from the surface, the range ends just above this depth")]
        [SerializeField] private int _bottomDepth;

        public BlockType Ore => _ore;
        public int TopDepth => _topDepth;
        public int BottomDepth => _bottomDepth;
    }
}
