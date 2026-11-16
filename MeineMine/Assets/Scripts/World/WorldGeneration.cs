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
        [SerializeField] private OreRange[] _oreRanges;
        [Tooltip("Share of the cells in its depth range that each ore takes, 0.07 is 7 %")]
        [Range(0f, 1f)]
        [SerializeField] private float _oreDensity = 0.07f;
        [SerializeField] private BlockType _foundation;
        [Tooltip("Blocks, centered in the world under the buildings")]
        [SerializeField] private int _foundationWidth = 34;
        [Tooltip("Blocks from the surface")]
        [SerializeField] private int _foundationDepth = 3;

        private void Start()
        {
            var rocks = new BlockType[_width, _depth];
            for (int x = 0; x < _width; x++)
            {
                for (int depth = 0; depth < _depth; depth++)
                {
                    rocks[x, RowOf(depth)] = RockAt(depth);
                }
            }
            // Blocks start as a copy of the rocks, the foundation and ores then replace some of them
            var blocks = (BlockType[,])rocks.Clone();
            PlaceFoundation(blocks);
            PlaceOres(blocks, rocks);
            _world.Fill(blocks, rocks);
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

        private void PlaceOres(BlockType[,] blocks, BlockType[,] rocks)
        {
            foreach (OreRange range in _oreRanges)
            {
                for (int x = 0; x < _width; x++)
                {
                    for (int depth = range.TopDepth; depth < range.BottomDepth; depth++)
                    {
                        int row = RowOf(depth);
                        // Ranges overlap -> an ore replaces only rock, never another ore or the foundation.
                        // UnityEngine.Random in full, System has a Random too.
                        if (blocks[x, row] == rocks[x, row] && UnityEngine.Random.value < _oreDensity)
                        {
                            blocks[x, row] = range.Ore;
                        }
                    }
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
