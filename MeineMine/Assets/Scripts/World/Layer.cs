using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>One rock layer, from the bottom of the layer above down to its own bottom depth</summary>
    [Serializable]
    public struct Layer
    {
        [SerializeField] private BlockType _rock;
        [Tooltip("Blocks from the surface, the layer ends just above this depth, its boundary waves around it")]
        [SerializeField] private int _bottomDepth;

        public BlockType Rock => _rock;
        public int BottomDepth => _bottomDepth;
    }
}
