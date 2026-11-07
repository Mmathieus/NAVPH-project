using System;
using UnityEngine;

namespace MeineMine
{
    /// <summary>Builds a new world at the start of the game and hands it to World</summary>
    public class WorldGeneration : MonoBehaviour
    {
        [SerializeField] private World _world;
        [Tooltip("Blocks")]
        [SerializeField] private int _width = 128;
        [Tooltip("Blocks")]
        [SerializeField] private int _depth = 100;
        [Tooltip("From the surface down, the last one must reach the bottom of the world")]
        [SerializeField] private Layer[] _layers;
        [SerializeField] private BlockType _foundation;
        [Tooltip("Blocks, centered in the world under the buildings")]
        [SerializeField] private int _foundationWidth = 30;
        [Tooltip("Blocks from the surface")]
        [SerializeField] private int _foundationDepth = 3;

        private void Start()
        {
            var blocks = new BlockType[_width, _depth];
            for (int x = 0; x < _width; x++)
            {
                for (int depth = 0; depth < _depth; depth++)
                {
                    blocks[x, RowOf(depth)] = RockAt(depth);
                }
            }
            PlaceFoundation(blocks);
            _world.Fill(blocks);
        }

        private BlockType RockAt(int depth)
        {
            foreach (Layer layer in _layers)
            {
                if (depth < layer.BottomDepth)
                {
                    return layer.Rock;
                }
            }
            throw new InvalidOperationException($"No layer reaches depth {depth}");
        }

        private void PlaceFoundation(BlockType[,] blocks)
        {
            int left = (_width - _foundationWidth) / 2;
            for (int x = left; x < left + _foundationWidth; x++)
            {
                for (int depth = 0; depth < _foundationDepth; depth++)
                {
                    blocks[x, RowOf(depth)] = _foundation;
                }
            }
        }

        // Rows count up from the bottom of the world, the same as in World
        private int RowOf(int depth)
        {
            return _depth - 1 - depth;
        }
    }
}
